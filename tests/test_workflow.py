import pytest
import os
from src.workflow.models import WorkflowState, Event, EventType, Job
from src.workflow.state_machine import StateMachine, StateTransitionError
from src.workflow.events import event_bus
from src.workflow.jobs import JobRepository
from src.workflow.recovery import RecoveryManager
from src.workflow.dispatcher import Dispatcher

@pytest.fixture
def temp_db(tmp_path):
    return str(tmp_path / "workflow.db")

def test_state_machine_valid_transitions():
    # Should not raise exception
    StateMachine.validate_transition(WorkflowState.PENDING, WorkflowState.LESSON_SELECTED)
    StateMachine.validate_transition(WorkflowState.WAITING_REVIEW, WorkflowState.APPROVED)

def test_state_machine_invalid_transitions():
    with pytest.raises(StateTransitionError):
        StateMachine.validate_transition(WorkflowState.PENDING, WorkflowState.PUBLISHED)

def test_recovery_manager(temp_db):
    repo = JobRepository(db_path=temp_db)
    
    # Create jobs in stuck states
    job1 = Job(job_id="1", lesson_id="L1", state=WorkflowState.RENDERING)
    job2 = Job(job_id="2", lesson_id="L2", state=WorkflowState.PUBLISHING)
    
    repo.create_job(job1)
    repo.create_job(job2)
    
    recovery = RecoveryManager(repo)
    
    # Track emitted events
    emitted = []
    def capture_event(e: Event):
        emitted.append(e)
        
    event_bus.subscribe(EventType.CONTENT_GENERATED, capture_event)
    event_bus.subscribe(EventType.REVIEW_APPROVED, capture_event)
    
    recovery.run_recovery()
    
    # Check updated states
    j1 = repo.get_job("1")
    assert j1.state == WorkflowState.CONTENT_GENERATED
    
    j2 = repo.get_job("2")
    assert j2.state == WorkflowState.APPROVED
    
    # Verify events were re-emitted
    assert len(emitted) == 2

def test_dispatcher(temp_db):
    repo = JobRepository(db_path=temp_db)
    dispatcher = Dispatcher(repo)
    
    # Simulate manual generate request
    event_bus.emit(Event(event_type=EventType.MANUAL_GENERATE_REQUESTED, payload={"lesson_id": "L100"}))
    
    jobs = repo.get_active_jobs()
    assert len(jobs) == 1
    assert jobs[0].lesson_id == "L100"
    assert jobs[0].state == WorkflowState.GENERATING_CONTENT

def test_job_repository_edge_cases(temp_db):
    repo = JobRepository(db_path=temp_db)
    # Test getting non-existent job
    assert repo.get_job("fake-id") is None
    
    # Test updating state of non-existent job (should fail silently or just do nothing)
    repo.update_job_state("fake-id", WorkflowState.COMPLETED)
        
    # Test JSON data preservation
    job = Job(job_id="json-test", lesson_id="L2", state=WorkflowState.PENDING, data={"key": "value"})
    repo.create_job(job)
    
    repo.update_job_data("json-test", {"key": "new_value", "extra": 123})
    
    fetched = repo.get_job("json-test")
    assert fetched.data["key"] == "new_value"
    assert fetched.data["extra"] == 123

