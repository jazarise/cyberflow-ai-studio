from datetime import datetime, timezone, timedelta
from .models import QueueJob, RetryPolicy

class RetryEngine:
    @staticmethod
    def calculate_next_retry(retry_count: int, policy: RetryPolicy) -> datetime:
        if policy.exponential_backoff:
            delay = policy.base_delay_seconds * (2 ** retry_count)
        else:
            delay = policy.base_delay_seconds
            
        return datetime.now(timezone.utc) + timedelta(seconds=delay)

    @staticmethod
    def handle_failure(job: QueueJob, error_msg: str, policy: RetryPolicy) -> bool:
        """
        Returns True if job is scheduled for retry, False if it exhausted retries.
        """
        job.last_error = error_msg
        job.retry_count += 1
        
        if job.retry_count > policy.max_retries:
            return False
            
        job.next_retry_at = RetryEngine.calculate_next_retry(job.retry_count - 1, policy)
        job.locked_at = None
        job.locked_by = None
        return True
