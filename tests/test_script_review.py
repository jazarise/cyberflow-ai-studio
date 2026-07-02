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
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass
    yield
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass

@pytest.fixture
def test_job():
    repo = ContentRepository()
    job = repo.create_job(
        ContentJobCreate(
            topic="Test Topic",
            difficulty="Beginner",
            duration="3 min",
            style="Tutorial",
            language="English"
        )
    )
    repo.update_job_content(job.id, "Title", "Hook", "Original Script", 100, "gemini-mock", 1.0)
    return repo.get_job(job.id)

def test_review_script_job_not_found():
    response = client.post("/api/content/invalid-uuid/review")
    assert response.status_code == 404

def test_review_script_not_ready():
    repo = ContentRepository()
    job = repo.create_job(ContentJobCreate(topic="Test", difficulty="Beginner", duration="30 sec", style="Educational", language="EN"))
    # Job is QUEUED, not SCRIPT_READY
    response = client.post(f"/api/content/{job.id}/review")
    assert response.status_code == 400
    assert "ready for review" in response.json()["detail"]

@patch('dashboard.backend.api.content.GeminiClient')
def test_review_script_success(mock_gemini_class, test_job):
    mock_instance = MagicMock()
    mock_gemini_class.return_value = mock_instance
    mock_instance.review_script.return_value = {
        "overall_score": 95,
        "technical_score": 98,
        "grammar_score": 90,
        "engagement_score": 95,
        "education_score": 97,
        "review_notes": "Suggestions: Make it more exciting",
        "revised_script": "This is the newly revised script.",
        "review_model": "gemini-1.5-pro",
        "review_time": 3.5
    }
    
    response = client.post(f"/api/content/{test_job.id}/review")
    assert response.status_code == 200
    assert response.json()["success"] is True
    
    time.sleep(0.5)
    
    repo = ContentRepository()
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.REVIEW_COMPLETED
    assert updated_job.current_stage == ContentStage.SCRIPT_REVIEWED
    assert updated_job.overall_score == 95
    assert updated_job.reviewed_script == "This is the newly revised script."
    # Original script should remain unchanged
    assert updated_job.script == "Original Script"

@patch('dashboard.backend.api.content.GeminiClient')
def test_review_script_failure(mock_gemini_class, test_job):
    mock_instance = MagicMock()
    mock_gemini_class.return_value = mock_instance
    mock_instance.review_script.side_effect = RuntimeError("Mocked API failure")
    
    response = client.post(f"/api/content/{test_job.id}/review")
    assert response.status_code == 200
    
    time.sleep(0.5)
    
    repo = ContentRepository()
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.REVIEW_FAILED
    assert updated_job.current_stage == ContentStage.SCRIPT_REVIEWING

def test_review_action_accept(test_job):
    repo = ContentRepository()
    repo.update_job_review(test_job.id, "Reviewed Script", 90, 90, 90, 90, 90, "Notes", "model", 1.0)
    
    response = client.post(f"/api/content/{test_job.id}/review/action", json={"action": "accept"})
    assert response.status_code == 200
    
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.SCRIPT_READY
    assert updated_job.current_stage == ContentStage.SCRIPT_REVIEWED
    assert updated_job.script == "Reviewed Script" # Script updated

def test_review_action_reject(test_job):
    repo = ContentRepository()
    repo.update_job_review(test_job.id, "Reviewed Script", 90, 90, 90, 90, 90, "Notes", "model", 1.0)
    
    response = client.post(f"/api/content/{test_job.id}/review/action", json={"action": "reject"})
    assert response.status_code == 200
    
    updated_job = repo.get_job(test_job.id)
    assert updated_job.status == ContentStatus.SCRIPT_READY
    assert updated_job.current_stage == ContentStage.SCRIPT_GENERATED
    assert updated_job.script == "Original Script" # Original preserved
