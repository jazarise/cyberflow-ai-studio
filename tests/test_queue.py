import pytest
import os
import time
from datetime import datetime, timezone, timedelta
from src.queue.models import QueueJob, QueueType, Priority, RetryPolicy
from src.queue.manager import QueueManager
from src.queue.persistence import SQLiteQueueStorage
from src.queue.validator import QueueValidator, InvalidQueueTransitionError
from src.queue.retry import RetryEngine

@pytest.fixture
def temp_db(tmp_path):
    return str(tmp_path / "queue.db")

def test_queue_validator():
    QueueValidator.validate_transition(QueueType.PENDING, QueueType.PROCESSING)
    with pytest.raises(InvalidQueueTransitionError):
        QueueValidator.validate_transition(QueueType.PENDING, QueueType.COMPLETED)

def test_retry_engine():
    policy = RetryPolicy(max_retries=3, base_delay_seconds=5, exponential_backoff=True)
    job = QueueJob(job_id="1", lesson_id="L1")
    
    # 1st failure (retry 0 -> 1): 5 * 2^0 = 5s
    will_retry = RetryEngine.handle_failure(job, "Error1", policy)
    assert will_retry == True
    assert job.retry_count == 1
    delay = (job.next_retry_at - datetime.now(timezone.utc)).total_seconds()
    assert 4 < delay < 6
    
    # 2nd failure (retry 1 -> 2): 5 * 2^1 = 10s
    RetryEngine.handle_failure(job, "Error2", policy)
    assert job.retry_count == 2
    delay = (job.next_retry_at - datetime.now(timezone.utc)).total_seconds()
    assert 9 < delay < 11
    
    # 3rd failure (retry 2 -> 3)
    RetryEngine.handle_failure(job, "Error3", policy)
    assert job.retry_count == 3
    
    # 4th failure (exhausted)
    will_retry = RetryEngine.handle_failure(job, "Error4", policy)
    assert will_retry == False

def test_priority_and_locking(temp_db):
    storage = SQLiteQueueStorage(temp_db)
    
    job1 = QueueJob(job_id="j1", lesson_id="L1", priority=Priority.NORMAL)
    job2 = QueueJob(job_id="j2", lesson_id="L1", priority=Priority.HIGH)
    job3 = QueueJob(job_id="j3", lesson_id="L1", priority=Priority.LOW)
    
    storage.enqueue(job1)
    storage.enqueue(job2)
    storage.enqueue(job3)
    
    # High priority should be dequeued first
    dequeued1 = storage.dequeue(QueueType.PENDING, "worker_1", 900)
    assert dequeued1.job_id == "j2"
    assert dequeued1.locked_by == "worker_1"
    
    # Normal priority next
    dequeued2 = storage.dequeue(QueueType.PENDING, "worker_2", 900)
    assert dequeued2.job_id == "j1"
    assert dequeued2.locked_by == "worker_2"
    
    # If worker_1 tries again, they only get LOW priority (j3) because j2 and j1 are locked
    dequeued3 = storage.dequeue(QueueType.PENDING, "worker_1", 900)
    assert dequeued3.job_id == "j3"
    
    # Queue empty
    dequeued4 = storage.dequeue(QueueType.PENDING, "worker_1", 900)
    assert dequeued4 is None
    
def test_lock_timeout(temp_db):
    storage = SQLiteQueueStorage(temp_db)
    
    # Job locked 20 minutes ago
    past_time = datetime.now(timezone.utc) - timedelta(minutes=20)
    job = QueueJob(job_id="stale_job", lesson_id="L1", locked_at=past_time, locked_by="dead_worker")
    storage.enqueue(job)
    
    # Dequeue with 15 minute timeout (900s) should grab the stale job
    dequeued = storage.dequeue(QueueType.PENDING, "new_worker", 900)
    assert dequeued is not None
    assert dequeued.job_id == "stale_job"
    assert dequeued.locked_by == "new_worker"
