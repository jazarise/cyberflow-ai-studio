from typing import Dict, List
from .models import MemoryEntry

class MemoryIndexer:
    """In-memory mock vector store."""
    
    def __init__(self):
        self.store: Dict[str, MemoryEntry] = {}
        
    def add(self, entry: MemoryEntry):
        self.store[entry.memory_id] = entry
        
    def get_all(self) -> List[MemoryEntry]:
        return list(self.store.values())
        
    def remove(self, memory_id: str):
        if memory_id in self.store:
            del self.store[memory_id]
