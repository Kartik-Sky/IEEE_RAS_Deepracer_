"""
WebSocket endpoint for streaming simulation frames
"""
import asyncio
from fastapi import WebSocket, WebSocketDisconnect, Query
from typing import Optional

from app.storage import storage
from app.simulation.manager import simulation_manager
from app.config import WS_HEARTBEAT_INTERVAL, FRAME_INTERVAL_MS


async def handle_simulation_websocket(
    websocket: WebSocket,
    session_id: str,
    start: Optional[int] = None
):
    """
    WebSocket handler for streaming simulation frames
    
    Args:
        websocket: WebSocket connection
        session_id: Simulation session ID
        start: Optional starting frame index (for catching up on historical frames)
    """
    await websocket.accept()
    
    try:
        # Verify session exists
        session = await storage.get_session(session_id)
        if not session:
            await websocket.send_json({
                "error": "Session not found",
                "code": 404
            })
            await websocket.close(code=1008)
            return
        
        # Get frame queue for this session
        frame_queue = simulation_manager.get_frame_queue(session_id)
        
        # If start index provided, send historical frames first
        if start is not None and start >= 0:
            total_frames = await storage.get_total_frames(session_id)
            historical_frames = await storage.get_frames(session_id, start, total_frames)
            
            for frame in historical_frames:
                try:
                    await websocket.send_json(frame.model_dump())
                    await asyncio.sleep(FRAME_INTERVAL_MS / 1000.0)  # Rate limit
                except Exception as e:
                    print(f"Error sending historical frame: {e}")
                    return
        
        # Stream live frames from queue
        heartbeat_task = asyncio.create_task(send_heartbeat(websocket))
        
        try:
            while True:
                # Wait for next frame from queue with timeout
                try:
                    frame = await asyncio.wait_for(frame_queue.get(), timeout=1.0)
                    
                    # None is sentinel for end of stream
                    if frame is None:
                        await websocket.send_json({
                            "type": "complete",
                            "message": "Simulation completed"
                        })
                        break
                    
                    # Send frame to client
                    await websocket.send_json(frame.model_dump())
                
                except asyncio.TimeoutError:
                    # No frame available, continue waiting
                    continue
                
                except Exception as e:
                    print(f"Error processing frame: {e}")
                    break
        
        finally:
            heartbeat_task.cancel()
            try:
                await heartbeat_task
            except asyncio.CancelledError:
                pass
    
    except WebSocketDisconnect:
        print(f"Client disconnected from session {session_id}")
    
    except Exception as e:
        print(f"WebSocket error for session {session_id}: {e}")
        try:
            await websocket.send_json({
                "error": "Internal server error",
                "code": 500
            })
        except:
            pass
    
    finally:
        # Cleanup
        try:
            await websocket.close()
        except:
            pass


async def send_heartbeat(websocket: WebSocket):
    """Send periodic heartbeat to keep connection alive"""
    try:
        while True:
            await asyncio.sleep(WS_HEARTBEAT_INTERVAL)
            try:
                await websocket.send_json({"type": "heartbeat"})
            except Exception as e:
                print(f"Heartbeat failed: {e}")
                break
    except asyncio.CancelledError:
        pass