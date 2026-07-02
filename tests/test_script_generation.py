import pytest
import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.content import ContentRepository, ContentStatus, ContentStage, ContentJobCreate
from src.workflow.config import config
import time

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

@pytest.fixture
def test_job():
    repo = ContentRepository()
    return repo.create_job(
        ContentJobCreate(
            topic="Test Topic",
            difficulty="Beginner",
            duration="3 min",
            style="Tutorial",
            language="English"
        )
    )

def test_generate_script_job_not_found():
    response = client.post("/api/content/invalid-uuid/generate")
    assert response.status_code == 404

def test_generate_script_not_queued(test_job):
    repo = ContentRepository()
    repo.update_job_status(test_job.id, ContentStatus.SCRIPT_READY)
    
    response = client.post(f"/api/content/{test_job.id}/generate")
    assert response.status_code == 400
    assert "QUEUED" in response.json()["detail"]

@patch('dashboard.backend.api.content.GeminiClient')
def test_generate_script_success(mock_gemini_class, test_job):
    # Setup mock
    mock_instance = MagicMock()
    mock_gemini_class.return_value = mock_instance
    mock_instance.generate_script.return_value = {
        "title": "Generated Title",
        "hook": "Generated Hook",
        "script": "Generated Script Body",
        "token_usage": 1500,
        "model": "gemini-1.5-flash",
        "generation_time": 2.5
    }
    
    # Trigger background generation
    response = client.post(f"/api/content/{test_job.id}/generate")
    assert response.status_code == 200
    assert response.json()["success"] is True
    
    # Wait briefly for the background task to complete (since we mocked time.sleep in tests, it's fast)
    time.sleep(0.5)
    
    # Verify DB state
    repo = ContentRepository()
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.SCRIPT_READY
    assert updated_job.current_stage == ContentStage.SCRIPT_GENERATED
    assert updated_job.title == "Generated Title"
    assert updated_job.script == "Generated Script Body"
    assert updated_job.token_usage == 1500

@patch('dashboard.backend.api.content.GeminiClient')
def test_generate_script_failure(mock_gemini_class, test_job):
    # Setup mock to raise error
    mock_instance = MagicMock()
    mock_gemini_class.return_value = mock_instance
    mock_instance.generate_script.side_effect = RuntimeError("Mocked API failure")
    
    # Trigger generation
    response = client.post(f"/api/content/{test_job.id}/generate")
    assert response.status_code == 200
    
    time.sleep(0.5)
    
    # Verify DB updated to FAILED
    repo = ContentRepository()
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.SCRIPT_FAILED
    # Stage remains SCRIPT_GENERATING to show where it failed
    assert updated_job.current_stage == ContentStage.SCRIPT_GENERATING
