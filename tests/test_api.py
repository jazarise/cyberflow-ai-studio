import pytest
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.jobs import JobRepository
from src.workflow.models import Job, WorkflowState
import uuid

client = TestClient(app)

import tempfile
import os

@pytest.fixture
def repo():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    repository = JobRepository(db_path=path)
    yield repository
    try:
        os.unlink(path)
    except PermissionError:
        pass

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "CyberFlow API is running"}

def test_get_jobs_empty(monkeypatch, repo):
    monkeypatch.setattr("dashboard.backend.api.jobs.JobRepository", lambda: repo)
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert response.json() == []

def test_get_jobs_populated(monkeypatch, repo):
    job = Job(job_id=str(uuid.uuid4()), lesson_id="lesson_1", state=WorkflowState.WAITING_REVIEW)
    repo.create_job(job)
    
    monkeypatch.setattr("dashboard.backend.api.jobs.JobRepository", lambda: repo)
    response = client.get("/api/jobs")
    
    assert response.status_code == 200
    jobs = response.json()
    assert len(jobs) == 1
    assert jobs[0]["id"] == job.job_id
    assert jobs[0]["status"] == "Waiting Review"
    assert jobs[0]["progress"] == 80

def test_get_job_by_id(monkeypatch, repo):
    job = Job(job_id=str(uuid.uuid4()), lesson_id="lesson_2", state=WorkflowState.PUBLISHING)
    repo.create_job(job)
    
    monkeypatch.setattr("dashboard.backend.api.jobs.JobRepository", lambda: repo)
    response = client.get(f"/api/jobs/{job.job_id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == job.job_id
    assert data["status"] == "Publishing"
    assert data["progress"] == 95

def test_get_job_not_found(monkeypatch, repo):
    monkeypatch.setattr("dashboard.backend.api.jobs.JobRepository", lambda: repo)
    response = client.get("/api/jobs/not-a-real-id")
    assert response.status_code == 404

def test_approve_job(monkeypatch):
    emitted = []
    def mock_emit(event):
        emitted.append(event)
        
    monkeypatch.setattr("dashboard.backend.api.jobs.event_bus.emit", mock_emit)
    response = client.post("/api/jobs/test-id/approve")
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert len(emitted) == 1
    assert emitted[0].job_id == "test-id"
    assert emitted[0].event_type.value == "REVIEW_APPROVED"
