from typing import List, Optional
from .models import MemoryEntry, MemoryQuery
from .indexing import MemoryIndexer
from .embeddings import EmbeddingsGenerator
from .retrieval import RetrievalEngine
from .governance import GovernanceEnforcer
from .events import uams_events, UAMSEvent, UAMSEventType

class MemoryManager:
    """Primary API for the UAMS."""
    
    def __init__(self):
        self.indexer = MemoryIndexer()
        self.embedder = EmbeddingsGenerator()
        self.retrieval_engine = RetrievalEngine(self.indexer, self.embedder)
        self.governance = GovernanceEnforcer()
        
    def store_memory(self, entry: MemoryEntry):
        # Generate embedding if needed
        if not entry.embedding and isinstance(entry.content, str):
            entry.embedding = self.embedder.generate(entry.content)
            
        self.indexer.add(entry)
        
        uams_events.emit(UAMSEvent(
            event_type=UAMSEventType.MEMORY_CREATED,
            memory_id=entry.memory_id,
            memory_type=entry.memory_type,
            owner_id=entry.owner_id,
            tenant_id=entry.tenant_id
        ))
        
    def retrieve_memory(self, query: MemoryQuery) -> List[MemoryEntry]:
        # Governance is strictly enforced inside retrieval engine as well
        return self.retrieval_engine.retrieve(query)
        
    def get_memory_by_id(self, memory_id: str, requesting_tenant_id: str) -> Optional[MemoryEntry]:
        mem = self.indexer.store.get(memory_id)
        if not mem:
            return None
            
        if not self.governance.validate_access(requesting_tenant_id, mem.tenant_id):
            return None
            
        return mem
