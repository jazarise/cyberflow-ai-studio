import pytest
import os
from unittest.mock import patch, MagicMock
from src.telegram.permissions import Permissions
from src.telegram.callbacks import CallbackHandler
from src.workflow.models import WorkflowState, Job
from src.workflow.jobs import JobRepository
from src.workflow.events import event_bus, EventType

def test_permissions(monkeypatch):
    monkeypatch.setenv("ALLOWED_TELEGRAM_USERS", "123, 456")
    
    assert Permissions.is_authorized(123) is True
    assert Permissions.is_authorized(456) is True
    assert Permissions.is_authorized(789) is False
    
    # Test fallback allowing all if empty
    monkeypatch.setenv("ALLOWED_TELEGRAM_USERS", "")
    assert Permissions.is_authorized(999) is True

def test_callback_approve(tmp_path):
    repo = JobRepository(db_path=str(tmp_path / "test.db"))
    job = Job(job_id="job123", lesson_id="test", state=WorkflowState.WAITING_REVIEW)
    repo.create_job(job)
    
    emitted = []
    def spy(event):
        emitted.append(event)
    event_bus.subscribe(EventType.REVIEW_APPROVED, spy)
    
    # Mock the callback handler's repo dependency since it's global inside the file
    with patch("src.telegram.callbacks.repo", repo):
        response = CallbackHandler.handle_callback("approve", "job123", 123, "testuser")
        
    assert "approved" in response
    assert len(emitted) == 1
    assert emitted[0].job_id == "job123"

def test_callback_invalid_state(tmp_path):
    repo = JobRepository(db_path=str(tmp_path / "test.db"))
    job = Job(job_id="job123", lesson_id="test", state=WorkflowState.PUBLISHED)
    repo.create_job(job)
    
    with patch("src.telegram.callbacks.repo", repo):
        response = CallbackHandler.handle_callback("approve", "job123", 123, "testuser")
        
    assert "Action ignored" in response

def test_callback_reject(tmp_path):
    repo = JobRepository(db_path=str(tmp_path / "test.db"))
    job = Job(job_id="job123", lesson_id="test", state=WorkflowState.WAITING_REVIEW)
    repo.create_job(job)
    
    with patch("src.telegram.callbacks.repo", repo):
        response = CallbackHandler.handle_callback("reject", "job123", 123, "testuser")
        
    assert "rejected" in response
    updated_job = repo.get_job("job123")
    assert updated_job.state == WorkflowState.REJECTED
