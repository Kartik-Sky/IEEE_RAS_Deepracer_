from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.storage import storage
from app.models import DeepRacerModel

router = APIRouter()

class CreateModelRequest(BaseModel):
    id: str
    name: str
    algorithm: str
    trainingStatus: str
    hyperparameters: dict
    createdAt: str
    lastModified: str

@router.post("/models", response_model=DeepRacerModel)
async def create_model(request: CreateModelRequest):
    """API endpoint to create a new DeepRacer model."""
    existing_model = await storage.get_model(request.id)
    if existing_model:
        raise HTTPException(status_code=400, detail="Model with this ID already exists.")
    
    new_model = DeepRacerModel(**request.dict())
    created_model = await storage.create_model(new_model)
    return created_model
