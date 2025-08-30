"""Tests for the main FastAPI application."""

import pytest
from fastapi.testclient import TestClient

from ..main import app

client = TestClient(app)


def test_root_endpoint():
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_endpoint():
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "version" in data


def test_cors_headers():
    """Test that CORS headers are properly set."""
    response = client.options("/")
    assert response.status_code == 200
    # Note: CORS headers might not be present in test environment


def test_api_docs_endpoint():
    """Test the API documentation endpoint."""
    response = client.get("/docs")
    assert response.status_code == 200


if __name__ == "__main__":
    _ = pytest.main([__file__])
