"""
In-memory storage with optional JSON persistence
"""
import json
import asyncio
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

from app.models import (
    DeepRacerModel, CarConfig, Track, SimulationSession, 
    SimulationFrame, SimulationMetadata
)
from app.config import MAX_SESSIONS_IN_MEMORY, PERSISTENCE_FILE


class Storage:
    """Singleton storage class for all entities"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._lock = asyncio.Lock()
        self._models: Dict[str, DeepRacerModel] = {}
        self._cars: Dict[str, CarConfig] = {}
        self._tracks: Dict[str, Track] = {}
        self._sessions: Dict[str, SimulationSession] = {}
        self._frames: Dict[str, List[SimulationFrame]] = {}  # sessionId -> frames
        
        self._initialize_default_data()
        self._initialized = True
    
    def _initialize_default_data(self):
        """Initialize with sample data"""
        # Default model
        self._models["model_ppo_001"] = DeepRacerModel(
            id="model_ppo_001",
            name="PPO Racer v1",
            algorithm="PPO",
            trainingStatus="trained",
            hyperparameters={"learning_rate": 0.0003, "gamma": 0.99},
            createdAt=datetime.now().isoformat(),
            lastModified=datetime.now().isoformat()
        )
        
        # Default car
        self._cars["car_default"] = CarConfig(
            id="car_default",
            name="Standard Racer",
            maxSpeed=2.5,
            acceleration=1.5,
            handling=0.8,
            color="#FF5733"
        )
        
        # Default track (simple oval)
        self._tracks["track_oval_basic"] = Track(
            id="track_oval_basic",
            name="Basic Oval",
            difficulty="Beginner",
            lengthMeters=50.0,
            backgroundColor="#2C3E50",
            width=50.0,
            segments=[
                {"id": "seg1", "type": "straight", "start": [100, 100], "end": [400, 100], "length": 300},
                {"id": "seg2", "type": "curve", "start": [400, 100], "end": [500, 200], 
                 "controlPoints": [[450, 100], [500, 150]], "curvature": 0.02, "length": 157},
                {"id": "seg3", "type": "straight", "start": [500, 200], "end": [500, 400], "length": 200},
                {"id": "seg4", "type": "curve", "start": [500, 400], "end": [400, 500],
                 "controlPoints": [[500, 450], [450, 500]], "curvature": 0.02, "length": 157},
                {"id": "seg5", "type": "straight", "start": [400, 500], "end": [100, 500], "length": 300},
                {"id": "seg6", "type": "curve", "start": [100, 500], "end": [0, 400],
                 "controlPoints": [[50, 500], [0, 450]], "curvature": 0.02, "length": 157},
                {"id": "seg7", "type": "straight", "start": [0, 400], "end": [0, 200], "length": 200},
                {"id": "seg8", "type": "curve", "start": [0, 200], "end": [100, 100],
                 "controlPoints": [[0, 150], [50, 100]], "curvature": 0.02, "length": 157}
            ],
            checkpoints=[
                {"id": 1, "position": [250, 100], "radius": 30},
                {"id": 2, "position": [500, 300], "radius": 30},
                {"id": 3, "position": [250, 500], "radius": 30},
                {"id": 4, "position": [0, 300], "radius": 30}
            ],
            startLine={"position": [100, 100], "rotation": 0.0}
        )
    
    # Models
    async def list_models(self) -> List[DeepRacerModel]:
        async with self._lock:
            return list(self._models.values())
    
    async def get_model(self, model_id: str) -> Optional[DeepRacerModel]:
        async with self._lock:
            return self._models.get(model_id)
    
    async def create_model(self, model: DeepRacerModel) -> DeepRacerModel:
        async with self._lock:
            self._models[model.id] = model
            return model
    
    async def update_model(self, model_id: str, model: DeepRacerModel) -> Optional[DeepRacerModel]:
        async with self._lock:
            if model_id in self._models:
                self._models[model_id] = model
                return model
            return None
    
    # Cars
    async def list_cars(self) -> List[CarConfig]:
        async with self._lock:
            return list(self._cars.values())
    
    async def get_car(self, car_id: str) -> Optional[CarConfig]:
        async with self._lock:
            return self._cars.get(car_id)
    
    async def create_car(self, car: CarConfig) -> CarConfig:
        async with self._lock:
            self._cars[car.id] = car
            return car
    
    # Tracks
    async def list_tracks(self) -> List[Track]:
        async with self._lock:
            return list(self._tracks.values())
    
    async def get_track(self, track_id: str) -> Optional[Track]:
        async with self._lock:
            return self._tracks.get(track_id)
    
    async def create_track(self, track: Track) -> Track:
        async with self._lock:
            self._tracks[track.id] = track
            return track
    
    # Sessions
    async def create_session(self, session: SimulationSession) -> str:
        async with self._lock:
            self._sessions[session.sessionId] = session
            self._frames[session.sessionId] = []
            return session.sessionId
    
    async def get_session(self, session_id: str) -> Optional[SimulationSession]:
        async with self._lock:
            return self._sessions.get(session_id)
    
    async def update_session(self, session_id: str, session: SimulationSession):
        async with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id] = session
    
    async def append_frame(self, session_id: str, frame: SimulationFrame):
        async with self._lock:
            if session_id not in self._frames:
                self._frames[session_id] = []
            self._frames[session_id].append(frame)
            
            # Update session total frames
            if session_id in self._sessions:
                self._sessions[session_id].totalFrames = len(self._frames[session_id])
    
    async def get_frames(self, session_id: str, start: int = 0, end: Optional[int] = None) -> List[SimulationFrame]:
        async with self._lock:
            frames = self._frames.get(session_id, [])
            if end is None:
                end = len(frames)
            return frames[start:end]
    
    async def get_total_frames(self, session_id: str) -> int:
        async with self._lock:
            return len(self._frames.get(session_id, []))
    
    # Persistence (stub for future DB integration)
    async def save_to_file(self):
        """Save sessions to JSON file"""
        try:
            Path(PERSISTENCE_FILE).parent.mkdir(parents=True, exist_ok=True)
            data = {
                "sessions": {k: v.model_dump() for k, v in self._sessions.items()},
                "frames": {k: [f.model_dump() for f in v] for k, v in self._frames.items()}
            }
            async with self._lock:
                with open(PERSISTENCE_FILE, 'w') as f:
                    json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Failed to save to file: {e}")
    
    async def load_from_file(self):
        """Load sessions from JSON file"""
        try:
            if Path(PERSISTENCE_FILE).exists():
                with open(PERSISTENCE_FILE, 'r') as f:
                    data = json.load(f)
                async with self._lock:
                    self._sessions = {k: SimulationSession(**v) for k, v in data.get("sessions", {}).items()}
                    self._frames = {k: [SimulationFrame(**f) for f in v] for k, v in data.get("frames", {}).items()}
        except Exception as e:
            print(f"Failed to load from file: {e}")


# Global storage instance
storage = Storage()