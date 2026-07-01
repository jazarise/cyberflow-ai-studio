import logging
from .models import Job, WorkflowState
from .jobs import JobRepository
from .events import event_bus, Event, EventType

logger = logging.getLogger(__name__)

class RecoveryManager:
    def __init__(self, job_repo: JobRepository):
        self.repo = job_repo

    def run_recovery(self):
        """Scans for jobs in transient states and reverts them to safe checkpoints."""
        logger.info("Running Workflow Recovery Manager...")
        active_jobs = self.repo.get_active_jobs()
        for job in active_jobs:
            if job.state == WorkflowState.GENERATING_CONTENT:
                logger.warning(f"Recovering Job {job.job_id} stuck in GENERATING_CONTENT -> reverting to LESSON_SELECTED")
                self.repo.update_job_state(job.job_id, WorkflowState.LESSON_SELECTED)
                # No event re-emit here, logic needs to be restarted manually or by scheduler
            elif job.state == WorkflowState.RENDERING:
                logger.warning(f"Recovering Job {job.job_id} stuck in RENDERING -> reverting to CONTENT_GENERATED")
                self.repo.update_job_state(job.job_id, WorkflowState.CONTENT_GENERATED)
                event_bus.emit(Event(event_type=EventType.CONTENT_GENERATED, job_id=job.job_id))
            elif job.state == WorkflowState.PUBLISHING:
                logger.warning(f"Recovering Job {job.job_id} stuck in PUBLISHING -> reverting to APPROVED")
                self.repo.update_job_state(job.job_id, WorkflowState.APPROVED)
                event_bus.emit(Event(event_type=EventType.REVIEW_APPROVED, job_id=job.job_id))
