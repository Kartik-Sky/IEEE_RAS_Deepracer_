"""
Unit tests for DeepRacer Backend API
"""
import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from fastapi import status

from app.main import app
from app.storage import storage


@pytest.fixture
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


