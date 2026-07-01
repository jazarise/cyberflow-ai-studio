import time
import logging
from typing import Dict
from ..events import security_events, SecurityEvent, SecurityEventType

logger = logging.getLogger(__name__)

class RateLimiter:
    """A basic in-memory token bucket rate limiter for API endpoints."""
    def __init__(self, requests_per_minute: int = 100):
        self.limit = requests_per_minute
        self.clients: Dict[str, dict] = {}

    def check_limit(self, client_ip: str) -> bool:
        now = time.time()
        
        if client_ip not in self.clients:
            self.clients[client_ip] = {"tokens": self.limit, "last_refill": now}
            
        client = self.clients[client_ip]
        
        # Refill tokens
        elapsed = now - client["last_refill"]
        tokens_to_add = elapsed * (self.limit / 60.0)
        
        if tokens_to_add > 0:
            client["tokens"] = min(self.limit, client["tokens"] + tokens_to_add)
            client["last_refill"] = now
            
        if client["tokens"] >= 1.0:
            client["tokens"] -= 1.0
            return True
            
        logger.warning(f"Rate limit exceeded for IP: {client_ip}")
        security_events.emit(SecurityEvent(
            event_type=SecurityEventType.RATE_LIMIT_EXCEEDED,
            payload={"client_ip": client_ip}
        ))
        
        return False
