import logging
from typing import Optional

from .queue import RenderQueue
from .registry import WorkerRegistry
from .models import WorkerStatus, JobStatus, RenderJob
from .events import render_events, RenderEvent, RenderEventType

logger = logging.getLogger(__name__)

class Scheduler:
    def __init__(self, queue: RenderQueue, registry: WorkerRegistry):
        self.queue = queue
        self.registry = registry

    def run_scheduling_loop(self):
        """Attempts to assign jobs from queue to available workers."""
        idle_workers = self.registry.get_idle_workers()
        if not idle_workers:
            return
            
        # Sort workers by capability (e.g., GPU first) for MVP we just take any
        idle_workers.sort(key=lambda w: (w.gpu is not None), reverse=True)
        
        for worker in idle_workers:
            job = self.queue.dequeue()
            if not job:
                break # Queue empty
                
            self._assign_job(job, worker.worker_id)
            
    def _assign_job(self, job: RenderJob, worker_id: str):
        job.status = JobStatus.ASSIGNED
        job.assigned_worker_id = worker_id
        
        self.registry.set_status(worker_id, WorkerStatus.BUSY, job.job_id)
        
        render_events.emit(RenderEvent(
            event_type=RenderEventType.WORKER_ASSIGNED,
            job_id=job.job_id,
            payload={"worker_id": worker_id}
        ))
        
        logger.info(f"Assigned Job {job.job_id} to Worker {worker_id}")
