import time
from functools import wraps
from .models import RetryPolicy
from .logging import setup_logger

logger = setup_logger(__name__)

def with_retry(policy: RetryPolicy = RetryPolicy()):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < policy.max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    import traceback
                    if attempts >= policy.max_retries:
                        logger.error(f"Function {func.__name__} failed after {attempts} attempts. Error: {e}")
                        logger.error(traceback.format_exc())
                        raise e
                    
                    delay = policy.base_delay_seconds * (2 ** (attempts - 1)) if policy.exponential_backoff else policy.base_delay_seconds
                    logger.warning(f"Function {func.__name__} failed. Retrying in {delay}s (Attempt {attempts}/{policy.max_retries})")
                    logger.warning(traceback.format_exc())
                    time.sleep(delay)
        return wrapper
    return decorator
