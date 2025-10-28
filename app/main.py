"""
FastAPI application entry point for AWS DeepRacer Backend
"""
from fastapi import FastAPI, WebSocket, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import asyncio

from app.api.routers import (
    models_router, cars_router, tracks_router, simulations_router
)
from app.ws.simulations_ws import handle_simulation_websocket
from app.storage import storage
from app.config import HOST, PORT

# Create FastAPI app
app = FastAPI(
    title="AWS DeepRacer Backend API",
    description="Production-quality backend for AWS DeepRacer simulation with REST and WebSocket support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(models_router)
app.include_router(cars_router)
app.include_router(tracks_router)
app.include_router(simulations_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AWS DeepRacer Backend API",
        "version": "1.0.0",
        "docs": "/docs",
        "websocket": "/ws/simulations/{session_id}"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.websocket("/ws/simulations/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str,
    start: Optional[int] = Query(None, description="Starting frame index for historical playback")
):
    """
    WebSocket endpoint for streaming simulation frames
    
    Usage:
        ws://localhost:8000/ws/simulations/{session_id}
        ws://localhost:8000/ws/simulations/{session_id}?start=100
    """
    await handle_simulation_websocket(websocket, session_id, start)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("Starting AWS DeepRacer Backend...")
    # Load any persisted data
    await storage.load_from_file()
    print("Backend ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("Shutting down AWS DeepRacer Backend...")
    # Save data to file
    await storage.save_to_file()
    print("Backend shutdown complete")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info"
    )