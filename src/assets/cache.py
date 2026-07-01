from collections import OrderedDict
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)

class AssetCache:
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.cache: OrderedDict[str, Any] = OrderedDict()
        
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            # Move to end to show it was recently used
            self.cache.move_to_end(key)
            logger.debug(f"Cache hit for {key}")
            return self.cache[key]
        return None
        
    def put(self, key: str, item: Any):
        self.cache[key] = item
        self.cache.move_to_end(key)
        if len(self.cache) > self.max_size:
            evicted = self.cache.popitem(last=False)
            logger.debug(f"Cache evicted {evicted[0]}")
            
    def clear(self):
        self.cache.clear()
