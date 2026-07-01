import time
from typing import Dict, Tuple

class RateLimitExceeded(Exception):
    pass

class RateLimiter:
    """In-memory rate limiter using a simple sliding window/token bucket mock."""
    
    def __init__(self):
        # Maps tenant_id -> (count, window_start_time)
        self.buckets: Dict[str, Tuple[int, float]] = {}
        self.window_size_seconds = 60
        
    def check_and_consume(self, tenant_id: str, limit: int = 100):
        current_time = time.time()
        
        if tenant_id not in self.buckets:
            self.buckets[tenant_id] = (1, current_time)
            return True
            
        count, window_start = self.buckets[tenant_id]
        
        if current_time - window_start > self.window_size_seconds:
            # Reset window
            self.buckets[tenant_id] = (1, current_time)
            return True
            
        if count >= limit:
            raise RateLimitExceeded(f"Rate limit of {limit} exceeded for {tenant_id}")
            
        self.buckets[tenant_id] = (count + 1, window_start)
        return True
