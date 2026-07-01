import os
from .models import RetryPolicy

class QueueConfig:
    def __init__(self):
        self.db_path = os.environ.get("QUEUE_DB_PATH", "queue.db")
        self.lock_timeout_seconds = int(os.environ.get("QUEUE_LOCK_TIMEOUT", "900")) # 15 mins
        self.default_retry_policy = RetryPolicy()
        self.worker_id = os.environ.get("WORKER_ID", f"worker_{os.getpid()}")

config = QueueConfig()
