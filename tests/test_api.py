"""
Unit tests for DeepRacer Backend API
"""
import pytest
import pytest_asyncio
import asyncio
from httpx import AsyncClient, ASGITransport
from fastapi import status

from app.main import app
from app.storage import storage


@pytest_asyncio.fixture(scope="session")
async def client():
    """Create async test client"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test root endpoint"""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check"""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_list_models(client):
    """Test listing models"""
    response = await client.get("/api/models/")
    assert response.status_code == 200
    models = response.json()
    assert isinstance(models, list)
    assert len(models) > 0


@pytest.mark.asyncio
async def test_get_model(client):
    """Test getting specific model"""
    response = await client.get("/api/models/model_ppo_001")
    assert response.status_code == 200
    model = response.json()
    assert model["id"] == "model_ppo_001"
    assert "algorithm" in model


@pytest.mark.asyncio
async def test_get_nonexistent_model(client):
    """Test getting non-existent model returns 404"""
    response = await client.get("/api/models/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_cars(client):
    """Test listing cars"""
    response = await client.get("/api/cars/")
    assert response.status_code == 200
    cars = response.json()
    assert isinstance(cars, list)
    assert len(cars) > 0


@pytest.mark.asyncio
async def test_get_car(client):
    """Test getting specific car"""
    response = await client.get("/api/cars/car_default")
    assert response.status_code == 200
    car = response.json()
    assert car["id"] == "car_default"
    assert "maxSpeed" in car


@pytest.mark.asyncio
async def test_list_tracks(client):
    """Test listing tracks"""
    response = await client.get("/api/tracks/")
    assert response.status_code == 200
    tracks = response.json()
    assert isinstance(tracks, list)
    assert len(tracks) > 0


@pytest.mark.asyncio
async def test_get_track(client):
    """Test getting specific track"""
    response = await client.get("/api/tracks/track_oval_basic")
    assert response.status_code == 200
    track = response.json()
    assert track["id"] == "track_oval_basic"
    assert "segments" in track
    assert "checkpoints" in track


@pytest.mark.asyncio
async def test_start_simulation(client):
    """Test starting a simulation"""
    response = await client.post("/api/simulations/start", json={
        "modelId": "model_ppo_001",
        "carId": "car_default",
        "trackId": "track_oval_basic",
        "mode": "timerial"
    })
    assert response.status_code == 201
    data = response.json()
    assert "sessionId" in data
    session_id = data["sessionId"]
    assert session_id.startswith("session_")
    
    # Wait a bit for frames to generate
    await asyncio.sleep(0.5)
    
    # Verify session exists
    session_response = await client.get(f"/api/simulations/{session_id}")
    assert session_response.status_code == 200
    session = session_response.json()
    assert session["sessionId"] == session_id
    assert session["metadata"]["status"] == "running"


@pytest.mark.asyncio
async def test_start_simulation_invalid_model(client):
    """Test starting simulation with invalid model"""
    response = await client.post("/api/simulations/start", json={
        "modelId": "invalid_model",
        "carId": "car_default",
        "trackId": "track_oval_basic",
        "mode": "timerial"
    })
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_simulation_frames(client):
    """Test getting paginated frames"""
    # Start simulation first
    start_response = await client.post("/api/simulations/start", json={
        "modelId": "model_ppo_001",
        "carId": "car_default",
        "trackId": "track_oval_basic",
        "mode": "timerial"
    })
    session_id = start_response.json()["sessionId"]
    
    # Wait for some frames to generate
    await asyncio.sleep(1.0)
    
    # Get frames
    frames_response = await client.get(f"/api/simulations/{session_id}/frames?start=0&end=10")
    assert frames_response.status_code == 200
    data = frames_response.json()
    assert "frames" in data
    assert "total" in data
    assert len(data["frames"]) <= 10
    
    # Verify frame structure
    if len(data["frames"]) > 0:
        frame = data["frames"][0]
        assert "timestamp" in frame
        assert "carState" in frame
        assert "trackId" in frame
        assert "position" in frame["carState"]
        assert "rotation" in frame["carState"]
        assert "speed" in frame["carState"]


@pytest.mark.asyncio
async def test_stop_simulation(client):
    """Test stopping a simulation"""
    # Start simulation
    start_response = await client.post("/api/simulations/start", json={
        "modelId": "model_ppo_001",
        "carId": "car_default",
        "trackId": "track_oval_basic",
        "mode": "timerial"
    })
    session_id = start_response.json()["sessionId"]
    
    # Wait a bit
    await asyncio.sleep(0.5)
    
    # Stop simulation
    stop_response = await client.post(f"/api/simulations/{session_id}/stop")
    assert stop_response.status_code == 200
    data = stop_response.json()
    assert data["status"] == "stopped"
    assert "finalStats" in data
    
    # Verify session is stopped
    session_response = await client.get(f"/api/simulations/{session_id}")
    session = session_response.json()
    assert session["metadata"]["status"] == "stopped"


@pytest.mark.asyncio
async def test_frames_pagination(client):
    """Test frame pagination edge cases"""
    # Start and wait for completion
    start_response = await client.post("/api/simulations/start", json={
        "modelId": "model_ppo_001",
        "carId": "car_default",
        "trackId": "track_oval_basic",
        "mode": "timerial"
    })
    session_id = start_response.json()["sessionId"]
    
    await asyncio.sleep(2.0)
    
    # Test various pagination scenarios
    response = await client.get(f"/api/simulations/{session_id}/frames?start=0&end=5")
    assert response.status_code == 200
    
    # Test invalid range
    response = await client.get(f"/api/simulations/{session_id}/frames?start=1000000")
    assert response.status_code == 400
    
    # Test start >= end
    response = await client.get(f"/api/simulations/{session_id}/frames?start=10&end=5")
    assert response.status_code == 400