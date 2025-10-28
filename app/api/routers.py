"""
API route handlers for all endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.models import (
    DeepRacerModel, CarConfig, Track, StartSimulationRequest,
    StartSimulationResponse, StopSimulationResponse, FramesResponse,
    ErrorResponse
)
from app.storage import storage
from app.simulation.manager import simulation_manager

# Models Router
models_router = APIRouter(prefix="/api/models", tags=["models"])

@models_router.get("/")
async def list_models():
    """List all ML models"""
    models = await storage.list_models()
    return models

@models_router.get("/{model_id}")
async def get_model(model_id: str):
    """Get specific model by ID"""
    model = await storage.get_model(model_id)
    if not model:
        raise HTTPException(status_code=404, detail={"error": "Model not found", "code": 404})
    return model

@models_router.post("/", status_code=201)
async def create_model(model: DeepRacerModel):
    """Create a new model"""
    created = await storage.create_model(model)
    return created

@models_router.put("/{model_id}")
async def update_model(model_id: str, model: DeepRacerModel):
    """Update existing model"""
    updated = await storage.update_model(model_id, model)
    if not updated:
        raise HTTPException(status_code=404, detail={"error": "Model not found", "code": 404})
    return updated


# Cars Router
cars_router = APIRouter(prefix="/api/cars", tags=["cars"])

@cars_router.get("/")
async def list_cars():
    """List all car configurations"""
    cars = await storage.list_cars()
    return cars

@cars_router.get("/{car_id}")
async def get_car(car_id: str):
    """Get specific car configuration"""
    car = await storage.get_car(car_id)
    if not car:
        raise HTTPException(status_code=404, detail={"error": "Car not found", "code": 404})
    return car

@cars_router.post("/", status_code=201)
async def create_car(car: CarConfig):
    """Create new car configuration"""
    created = await storage.create_car(car)
    return created


# Tracks Router
tracks_router = APIRouter(prefix="/api/tracks", tags=["tracks"])

@tracks_router.get("/")
async def list_tracks():
    """List all tracks"""
    tracks = await storage.list_tracks()
    return tracks

@tracks_router.get("/{track_id}")
async def get_track(track_id: str):
    """Get specific track"""
    track = await storage.get_track(track_id)
    if not track:
        raise HTTPException(status_code=404, detail={"error": "Track not found", "code": 404})
    return track

@tracks_router.post("/", status_code=201)
async def create_track(track: Track):
    """Create new track"""
    created = await storage.create_track(track)
    return created


# Simulations Router
simulations_router = APIRouter(prefix="/api/simulations", tags=["simulations"])

@simulations_router.post("/start", status_code=201, response_model=StartSimulationResponse)
async def start_simulation(request: StartSimulationRequest):
    """
    Start a new simulation session
    Returns immediately with session ID while generation happens in background
    """
    try:
        session_id = await simulation_manager.start_simulation(
            model_id=request.modelId,
            car_id=request.carId,
            track_id=request.trackId,
            mode=request.mode
        )
        return StartSimulationResponse(sessionId=session_id)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail={"error": str(e), "code": 400})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": "Internal server error", "code": 500})

@simulations_router.post("/{session_id}/stop")
async def stop_simulation(session_id: str):
    """Stop a running simulation"""
    try:
        result = await simulation_manager.stop_simulation(session_id)
        return result
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail={"error": str(e), "code": 404})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": "Internal server error", "code": 500})

@simulations_router.get("/{session_id}")
async def get_simulation(session_id: str):
    """Get simulation session metadata"""
    session = await storage.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail={"error": "Session not found", "code": 404})
    return session

@simulations_router.get("/{session_id}/frames", response_model=FramesResponse)
async def get_simulation_frames(
    session_id: str,
    start: int = Query(0, ge=0, description="Start frame index"),
    end: Optional[int] = Query(None, ge=0, description="End frame index (exclusive)")
):
    """
    Get paginated simulation frames
    Returns frames in range [start, end)
    """
    session = await storage.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail={"error": "Session not found", "code": 404})
    
    total = await storage.get_total_frames(session_id)
    
    # Validate and adjust end
    if end is None or end > total:
        end = total
    
    if start > total:
        raise HTTPException(status_code=400, detail={"error": "Start index out of range", "code": 400})
    
    if start >= end:
        raise HTTPException(status_code=400, detail={"error": "Invalid range: start must be less than end", "code": 400})
    
    frames = await storage.get_frames(session_id, start, end)
    
    return FramesResponse(
        frames=frames,
        total=total,
        start=start,
        end=end
    )