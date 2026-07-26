import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from app.main import app

client = TestClient(app)

def test_liveness_probe():
    response = client.get("/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "project" in data
    assert data["status"] == "healthy"

def test_openapi_schema():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "info" in response.json()
    assert "paths" in response.json()

@patch("sqlalchemy.ext.asyncio.AsyncEngine.begin")
def test_readiness_probe_success(mock_begin):
    # Mocking the async context manager and execute
    mock_conn = AsyncMock()
    mock_conn.execute = AsyncMock()
    
    mock_context_manager = AsyncMock()
    mock_context_manager.__aenter__.return_value = mock_conn
    
    mock_begin.return_value = mock_context_manager

    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"

@patch("sqlalchemy.ext.asyncio.AsyncEngine.begin")
def test_readiness_probe_failure(mock_begin):
    # If the DB fails to connect, it should raise a 503
    mock_begin.side_effect = Exception("DB down")
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["error"]["message"] == "Service unavailable (DB unreachable)"
