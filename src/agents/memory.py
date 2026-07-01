import logging
from typing import Dict, Any, Optional
from .models import MemoryBlock

logger = logging.getLogger(__name__)

class SharedMemoryManager:
    """Hierarchical key-value store for agent context passing."""
    
    def __init__(self):
        # scope -> key -> value
        self.store: Dict[str, Dict[str, Any]] = {
            "session": {},
            "workflow": {},
            "organization": {},
            "global": {}
        }
        
    def write(self, key: str, value: Any, scope: str = "workflow"):
        if scope not in self.store:
            raise ValueError(f"Invalid memory scope: {scope}")
            
        logger.info(f"Writing to {scope} memory: {key}")
        self.store[scope][key] = value
        
    def read(self, key: str, scope: str = "workflow") -> Optional[Any]:
        return self.store.get(scope, {}).get(key)
        
    def resolve_context(self, required_keys: list, scope: str = "workflow") -> Dict[str, Any]:
        """Convenience method to grab multiple context keys at once."""
        return {k: self.read(k, scope) for k in required_keys}
