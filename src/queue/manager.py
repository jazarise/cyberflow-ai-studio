from .models import QueueJob, QueueType
from .persistence import BaseQueueStorage, SQLiteQueueStorage
from .validator import QueueValidator
import logging

logger = logging.getLogger(__name__)

class QueueManager:
    def __init__(self, storage: BaseQueueStorage = None):
        self.storage = storage or SQLiteQueueStorage()

    def enqueue_job(self, job: QueueJob):
        logger.info(f"Enqueueing job {job.job_id} into {job.queue_type.value}")
        self.storage.enqueue(job)

    def transition_job(self, job: QueueJob, target_queue: QueueType):
        QueueValidator.validate_transition(job.queue_type, target_queue)
        logger.info(f"Transitioning job {job.job_id} from {job.queue_type.value} to {target_queue.value}")
        job.queue_type = target_queue
        # Auto-release lock on successful transition
        job.locked_at = None
        job.locked_by = None
        self.storage.update_job(job)
        
    def get_storage(self) -> BaseQueueStorage:
        return self.storage
