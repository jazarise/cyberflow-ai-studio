import pytest
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.content import ContentRepository
import os
from src.workflow.config import config

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_teardown():
    # Setup: ensure clean db
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass
    yield
    # Teardown
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass

def test_create_content_job_success():
    payload = {
        "topic": "TCP/IP Protocol",
        "difficulty": "Beginner",
        "duration": "5 min",
        "style": "Educational",
        "language": "English"
    }
    
    response = client.post("/api/content", json=payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["success"] is True
    assert "job_id" in data
    assert data["status"] == "QUEUED"
    assert data["current_stage"] == "TOPIC_RECEIVED"

def test_create_content_job_missing_topic():
    payload = {
        "difficulty": "Beginner",
        "duration": "5 min",
        "style": "Educational"
    }
    
    response = client.post("/api/content", json=payload)
    # FastAPI default validation error is 422 Unprocessable Entity
    assert response.status_code == 422

def test_create_content_job_invalid_difficulty():
    payload = {
        "topic": "TCP",
        "difficulty": "Extreme",  # Invalid
        "duration": "5 min",
        "style": "Educational"
    }
    
    response = client.post("/api/content", json=payload)
    assert response.status_code == 422

def test_persistence_across_restarts():
    # Simulate first "run"
    repo1 = ContentRepository()
    payload = {
        "topic": "Persisted Topic",
        "difficulty": "Beginner",
        "duration": "3 min",
        "style": "Tutorial"
    }
    resp = client.post("/api/content", json=payload)
    job_id = resp.json()["job_id"]
    
    # Simulate restart by creating a new repository instance
    repo2 = ContentRepository()
    job = repo2.get_job(job_id)
    assert job is not None
    assert job.topic == "Persisted Topic"

def test_get_all_jobs():
    payload = {
        "topic": "List Test",
        "difficulty": "Beginner",
        "duration": "3 min",
        "style": "Tutorial"
    }
    client.post("/api/content", json=payload)
    
    response = client.get("/api/content")
    assert response.status_code == 200
    jobs = response.json()
    assert len(jobs) >= 1
    assert jobs[0]["topic"] == "List Test"

def test_get_single_job():
    payload = {
        "topic": "Single Test",
        "difficulty": "Advanced",
        "duration": "10 min",
        "style": "Whiteboard"
    }
    resp = client.post("/api/content", json=payload)
    job_id = resp.json()["job_id"]
    
    response = client.get(f"/api/content/{job_id}")
    assert response.status_code == 200
    job = response.json()
    assert job["topic"] == "Single Test"
    assert job["id"] == job_id

def test_get_single_job_not_found():
    response = client.get("/api/content/fake-uuid-1234")
    assert response.status_code == 404
