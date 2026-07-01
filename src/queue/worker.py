import logging
import time
from typing import Callable, Any
from .manager import QueueManager
from .models import QueueType, QueueJob
from .retry import RetryEngine
from .config import config

logger = logging.getLogger(__name__)

class WorkerEngine:
    def __init__(self, manager: QueueManager, queue_type: QueueType):
        self.manager = manager
        self.queue_type = queue_type
        self.worker_id = config.worker_id
        self.lock_timeout = config.lock_timeout_seconds
        
    def process_one(self, execute_func: Callable[[QueueJob], Any]) -> bool:
        """Pulls a job, locks it, executes the logic. Returns True if job was processed."""
        job = self.manager.storage.dequeue(self.queue_type, self.worker_id, self.lock_timeout)
        if not job:
            return False
            
        logger.info(f"Worker {self.worker_id} acquired lock on job {job.job_id}")
        
        try:
            # Execute business logic
            execute_func(job)
        except Exception as e:
            logger.error(f"Worker {self.worker_id} failed job {job.job_id}: {e}")
            will_retry = RetryEngine.handle_failure(job, str(e), config.default_retry_policy)
            if not will_retry:
                logger.error(f"Job {job.job_id} exhausted retries. Moving to FAILED.")
                self.manager.transition_job(job, QueueType.FAILED)
            else:
                # Update job with new retry timestamps
                self.manager.storage.update_job(job)
                
        return True
