import time
from .indexing import MemoryIndexer
from .events import uams_events, UAMSEvent, UAMSEventType

class ForgettingEngine:
    """Prunes expired memories based on retention policy."""
    
    def __init__(self, indexer: MemoryIndexer):
        self.indexer = indexer
        
    def prune(self):
        now = time.time()
        to_delete = []
        
        for mem in self.indexer.get_all():
            if mem.retention.expires_at and mem.retention.expires_at < now:
                to_delete.append(mem)
                
        for mem in to_delete:
            self.indexer.remove(mem.memory_id)
            uams_events.emit(UAMSEvent(
                event_type=UAMSEventType.MEMORY_DELETED,
                memory_id=mem.memory_id,
                tenant_id=mem.tenant_id,
                payload={"reason": "EXPIRED"}
            ))
            
        return len(to_delete)
