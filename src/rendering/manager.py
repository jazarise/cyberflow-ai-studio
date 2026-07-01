import logging
from typing import Optional
from .models import RenderJob, WorkerNode, JobStatus, WorkerStatus
from .queue import RenderQueue
from .registry import WorkerRegistry
from .scheduler import Scheduler
from .worker import RenderWorker
from .validator import OutputValidator
from .events import render_events, RenderEvent, RenderEventType

logger = logging.getLogger(__name__)

class RenderingManager:
    """Facade for the Distributed Rendering Engine."""
    def __init__(self):
        self.queue = RenderQueue()
        self.registry = WorkerRegistry()
        self.scheduler = Scheduler(self.queue, self.registry)
        self.validator = OutputValidator()
        self.max_retries = 3

    def submit_job(self, job: RenderJob):
        self.queue.enqueue(job)
        self.scheduler.run_scheduling_loop()

    def register_worker(self, worker: WorkerNode):
        self.registry.register(worker)
        self.scheduler.run_scheduling_loop()

    def process_job_execution(self, job: RenderJob, worker: RenderWorker):
        """Mocks the lifecycle from the worker's perspective."""
        render_events.emit(RenderEvent(
            event_type=RenderEventType.RENDER_STARTED,
            job_id=job.job_id,
            payload={"worker_id": worker.worker_id}
        ))
        
        success = worker.execute(job)
        
        if success:
            job.status = JobStatus.VALIDATING
            is_valid = self.validator.validate(job)
            
            if is_valid:
                job.status = JobStatus.COMPLETED
                self.registry.set_status(worker.worker_id, WorkerStatus.IDLE)
                render_events.emit(RenderEvent(
                    event_type=RenderEventType.RENDER_COMPLETED,
                    job_id=job.job_id,
                    payload={"output_path": job.output_path}
                ))
            else:
                self._handle_failure(job, worker.worker_id, "Validation failed")
        else:
            self._handle_failure(job, worker.worker_id, "Execution failed")
            
        # Trigger scheduling for any queued jobs
        self.scheduler.run_scheduling_loop()

    def _handle_failure(self, job: RenderJob, worker_id: str, reason: str):
        job.retry_count += 1
        self.registry.set_status(worker_id, WorkerStatus.IDLE)
        
        if job.retry_count <= self.max_retries:
            job.status = JobStatus.PENDING
            job.assigned_worker_id = None
            logger.warning(f"Job {job.job_id} failed ({reason}), retrying ({job.retry_count}/{self.max_retries})")
            self.queue.enqueue(job)
        else:
            job.status = JobStatus.FAILED
            logger.error(f"Job {job.job_id} permanently failed: {reason}")
            render_events.emit(RenderEvent(
                event_type=RenderEventType.RENDER_FAILED,
                job_id=job.job_id,
                payload={"reason": reason}
            ))
