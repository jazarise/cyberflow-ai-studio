import pytest
import os
import shutil
from src.rendering.manager import RenderingManager
from src.rendering.models import RenderJob, WorkerNode, WorkerStatus, JobStatus
from src.rendering.worker import RenderWorker

def setup_module(module):
    if os.path.exists("data/renders"):
        shutil.rmtree("data/renders")

def test_render_queue_priority():
    manager = RenderingManager()
    
    # Submit jobs
    job1 = RenderJob(job_id="job_low", priority=1)
    job2 = RenderJob(job_id="job_high", priority=10)
    job3 = RenderJob(job_id="job_med", priority=5)
    
    manager.submit_job(job1)
    manager.submit_job(job2)
    manager.submit_job(job3)
    
    assert manager.queue.size() == 3
    
    # Verify dequeue respects priority
    assert manager.queue.dequeue().job_id == "job_high"
    assert manager.queue.dequeue().job_id == "job_med"
    assert manager.queue.dequeue().job_id == "job_low"

def test_end_to_end_distributed_rendering():
    manager = RenderingManager()
    
    # 1. Register a worker
    node = WorkerNode(worker_id="gpu-worker-1", gpu="RTX4090")
    manager.register_worker(node)
    
    assert manager.registry.workers["gpu-worker-1"].status == WorkerStatus.IDLE
    
    # 2. Submit a job
    job = RenderJob(job_id="test_render_01", priority=1)
    manager.submit_job(job)
    
    # Scheduler should have automatically assigned it
    assert manager.queue.size() == 0
    assert job.status == JobStatus.ASSIGNED
    assert job.assigned_worker_id == "gpu-worker-1"
    assert manager.registry.workers["gpu-worker-1"].status == WorkerStatus.BUSY
    
    # 3. Simulate execution
    worker_exec = RenderWorker(worker_id="gpu-worker-1")
    manager.process_job_execution(job, worker_exec)
    
    # 4. Verification
    assert job.status == JobStatus.COMPLETED
    assert os.path.exists(job.output_path)
    assert manager.registry.workers["gpu-worker-1"].status == WorkerStatus.IDLE

def test_render_failure_and_retry():
    manager = RenderingManager()
    node = WorkerNode(worker_id="worker-fail")
    manager.register_worker(node)
    
    job = RenderJob(job_id="test_fail")
    manager.submit_job(job)
    
    # Force failure by deleting directory so validator fails
    worker_exec = RenderWorker(worker_id="worker-fail")
    
    class BadWorker(RenderWorker):
        def execute(self, job):
            return False # Immediate failure
            
    bad_worker = BadWorker(worker_id="worker-fail")
    manager.process_job_execution(job, bad_worker)
    
    # Job should have been re-assigned to the idle worker by the scheduler
    assert job.retry_count == 1
    assert manager.queue.size() == 0
    assert job.status == JobStatus.ASSIGNED
    assert manager.registry.workers["worker-fail"].status == WorkerStatus.BUSY
