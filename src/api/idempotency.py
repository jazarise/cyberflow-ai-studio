import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class IdempotencyStore:
    """In-memory store for idempotency keys to safely retry API requests."""
    
    def __init__(self):
        # Maps idempotency_key -> response payload
        self.cache: Dict[str, Any] = {}
        
    def check_key(self, key: str) -> Optional[Any]:
        if key in self.cache:
            logger.info(f"Idempotency cache hit for key: {key}")
            return self.cache[key]
        return None
        
    def store_key(self, key: str, payload: Any):
        logger.debug(f"Storing idempotency payload for key: {key}")
        self.cache[key] = payload
