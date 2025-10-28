"""
Simulation session lifecycle manager
"""
import asyncio
import uuid
from datetime import datetime
from typing import Dict, Optional
from collections import defaultdict

from app.models import SimulationSession, SimulationMetadata, SimulationFrame
from app.simulation.generator import SimulationGenerator
from app.storage import storage
from app.config import DEFAULT_FRAMES_COUNT, FRAME_INTERVAL_MS


class SimulationManager:
    """Manages simulation sessions and background generation tasks"""
    
    def __init__(self):
        self._tasks: Dict[str, asyncio.Task] = {}
        self._frame_queues: Dict[str, asyncio.Queue] = defaultdict(asyncio.Queue)
        self._stop_events: Dict[str, asyncio.Event] = {}
    
    async def start_simulation(
        self,
        model_id: str,
        car_id: str,
        track_id: str,
        mode: str = "timerial"
    ) -> str:
        """
        Start a new simulation session
        Returns session ID immediately while generation happens in background
        """
        # Validate entities exist
        model = await storage.get_model(model_id)
        if not model:
            raise ValueError(f"Model {model_id} not found")
        
        car = await storage.get_car(car_id)
        if not car:
            raise ValueError(f"Car {car_id} not found")
        
        track = await storage.get_track(track_id)
        if not track:
            raise ValueError(f"Track {track_id} not found")
        
        # Create session
        session_id = f"session_{uuid.uuid4().hex[:12]}"
        
        metadata = SimulationMetadata(
            modelId=model_id,
            carId=car_id,
            trackId=track_id,
            mode=mode,
            startTime=datetime.now().isoformat(),
            status="running"
        )
        
        session = SimulationSession(
            sessionId=session_id,
            metadata=metadata,
            frames=[],
            totalFrames=0
        )
        
        await storage.create_session(session)
        
        # Create stop event for this session
        self._stop_events[session_id] = asyncio.Event()
        
        # Start background generation task
        task = asyncio.create_task(
            self._generate_and_stream(session_id, track, car)
        )
        self._tasks[session_id] = task
        
        return session_id
    
    async def stop_simulation(self, session_id: str) -> Dict:
        """Stop a running simulation"""
        session = await storage.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Signal stop to background task
        if session_id in self._stop_events:
            self._stop_events[session_id].set()
        
        # Cancel task if still running
        if session_id in self._tasks:
            task = self._tasks[session_id]
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            del self._tasks[session_id]
        
        # Update session status
        session.metadata.status = "stopped"
        await storage.update_session(session_id, session)
        
        # Compute final stats
        total_frames = await storage.get_total_frames(session_id)
        frames = await storage.get_frames(session_id, 0, total_frames)
        
        final_stats = self._compute_final_stats(frames)
        session.finalStats = final_stats
        await storage.update_session(session_id, session)
        
        return {
            "status": "stopped",
            "finalStats": final_stats
        }
    
    async def _generate_and_stream(self, session_id: str, track, car):
        """
        Background task to generate frames and stream them
        Generates frames progressively and notifies WebSocket clients
        """
        try:
            # Create generator
            generator = SimulationGenerator(track, car, DEFAULT_FRAMES_COUNT)
            
            # Generate all frames (in production, this could be real-time inference)
            frames = generator.generate_frames()
            
            # Stream frames progressively
            for i, frame in enumerate(frames):
                # Check if we should stop
                if session_id in self._stop_events and self._stop_events[session_id].is_set():
                    break
                
                # Store frame
                await storage.append_frame(session_id, frame)
                
                # Notify WebSocket clients via queue
                if session_id in self._frame_queues:
                    await self._frame_queues[session_id].put(frame)
                
                # Simulate generation delay (remove in production with real inference)
                await asyncio.sleep(FRAME_INTERVAL_MS / 1000.0)
            
            # Mark session as completed
            session = await storage.get_session(session_id)
            if session:
                session.metadata.status = "completed"
                
                # Compute final stats
                total_frames = await storage.get_total_frames(session_id)
                all_frames = await storage.get_frames(session_id, 0, total_frames)
                session.finalStats = self._compute_final_stats(all_frames)
                
                await storage.update_session(session_id, session)
            
            # Signal completion to WebSocket clients
            if session_id in self._frame_queues:
                await self._frame_queues[session_id].put(None)  # Sentinel
        
        except asyncio.CancelledError:
            # Task was cancelled
            session = await storage.get_session(session_id)
            if session:
                session.metadata.status = "stopped"
                await storage.update_session(session_id, session)
            raise
        
        except Exception as e:
            # Handle errors
            print(f"Error in simulation generation for {session_id}: {e}")
            session = await storage.get_session(session_id)
            if session:
                session.metadata.status = "failed"
                await storage.update_session(session_id, session)
        
        finally:
            # Cleanup
            if session_id in self._stop_events:
                del self._stop_events[session_id]
    
    def _compute_final_stats(self, frames: list) -> Dict:
        """Compute final statistics from frames"""
        if not frames:
            return {
                "totalFrames": 0,
                "duration": 0,
                "averageSpeed": 0,
                "averageReward": 0,
                "checkpointsReached": 0
            }
        
        total_reward = 0
        total_speed = 0
        checkpoints = set()
        
        for frame in frames:
            total_reward += frame.carState.reward
            total_speed += frame.carState.speed
            if frame.checkpointReached is not None:
                checkpoints.add(frame.checkpointReached)
        
        duration = frames[-1].timestamp / 1000.0  # Convert to seconds
        
        return {
            "totalFrames": len(frames),
            "duration": duration,
            "averageSpeed": total_speed / len(frames),
            "averageReward": total_reward / len(frames),
            "checkpointsReached": len(checkpoints),
            "maxSpeed": max(f.carState.speed for f in frames),
            "minSpeed": min(f.carState.speed for f in frames)
        }
    
    def get_frame_queue(self, session_id: str) -> asyncio.Queue:
        """Get or create frame queue for WebSocket streaming"""
        return self._frame_queues[session_id]
    
    def cleanup_session(self, session_id: str):
        """Cleanup resources for a session"""
        if session_id in self._frame_queues:
            del self._frame_queues[session_id]
        if session_id in self._stop_events:
            del self._stop_events[session_id]
        if session_id in self._tasks:
            del self._tasks[session_id]


# Global manager instance
simulation_manager = SimulationManager()