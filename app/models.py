"""
Pydantic models for AWS DeepRacer Backend API
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional, Tuple, Dict, Any
from datetime import datetime

Coord = Tuple[float, float]

class DeepRacerModel(BaseModel):
    """ML model configuration"""
    id: str
    name: str
    algorithm: Literal["PPO", "SAC", "DDPG"]
    trainingStatus: Literal["trained", "training", "failed"]
    hyperparameters: Dict[str, Any]
    createdAt: str
    lastModified: str

class CarConfig(BaseModel):
    """Car physical configuration"""
    id: str
    name: str
    maxSpeed: float = Field(gt=0, description="Maximum speed in m/s")
    acceleration: float = Field(gt=0)
    handling: float = Field(ge=0, le=1, description="Handling coefficient 0-1")
    color: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")

class TrackSegment(BaseModel):
    """Track segment definition"""
    id: str
    type: Literal["straight", "curve"]
    start: Coord
    end: Coord
    controlPoints: Optional[List[Coord]] = None
    curvature: Optional[float] = None
    length: Optional[float] = None
    
    @field_validator('controlPoints')
    @classmethod
    def validate_control_points(cls, v, info):
        if info.data.get('type') == 'curve' and v is None:
            raise ValueError("Curve segments must have controlPoints")
        return v

class Checkpoint(BaseModel):
    """Track checkpoint"""
    id: int
    position: Coord
    radius: float = 30.0

class StartLine(BaseModel):
    """Starting line configuration"""
    position: Coord
    rotation: float

class Track(BaseModel):
    """Complete track definition"""
    id: str
    name: str
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]
    lengthMeters: float
    backgroundColor: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")
    width: float
    segments: List[TrackSegment]
    checkpoints: List[Checkpoint]
    startLine: StartLine

class CarState(BaseModel):
    """Real-time car state"""
    position: Coord
    rotation: float = Field(description="Rotation in radians")
    speed: float
    steeringAngle: float = Field(ge=-1.0, le=1.0)
    acceleration: float
    reward: float = Field(ge=0, le=100)

class SimulationFrame(BaseModel):
    """Single simulation frame"""
    timestamp: int = Field(description="Milliseconds since session start")
    carState: CarState
    trackId: str
    checkpointReached: Optional[int] = None

class SimulationMetadata(BaseModel):
    """Session metadata"""
    modelId: str
    carId: str
    trackId: str
    mode: Literal["timerial", "training"]
    startTime: str
    status: Literal["running", "completed", "stopped", "failed"] = "running"

class SimulationSession(BaseModel):
    """Complete simulation session"""
    sessionId: str
    metadata: SimulationMetadata
    frames: List[SimulationFrame] = []
    totalFrames: int = 0
    finalStats: Optional[Dict[str, Any]] = None

class StartSimulationRequest(BaseModel):
    """Request body for starting simulation"""
    modelId: str
    carId: str
    trackId: str
    mode: Literal["timerial", "training"] = "timerial"

class StartSimulationResponse(BaseModel):
    """Response for starting simulation"""
    sessionId: str

class StopSimulationResponse(BaseModel):
    """Response for stopping simulation"""
    status: str
    finalStats: Dict[str, Any]

class FramesResponse(BaseModel):
    """Paginated frames response"""
    frames: List[SimulationFrame]
    total: int
    start: int
    end: int

class ErrorResponse(BaseModel):
    """Error response format"""
    error: str
    code: int