from typing import List
from .models import MemoryEntry, MemoryType, Provenance
from .events import uams_events, UAMSEvent, UAMSEventType
from .indexing import MemoryIndexer

class ConsolidationEngine:
    """Extracts procedural rules from episodic traces."""
    
    def __init__(self, indexer: MemoryIndexer):
        self.indexer = indexer
        
    def consolidate(self, episodic_memories: List[MemoryEntry]) -> MemoryEntry:
        # Stub logic to simulate LLM synthesis
        rule_content = f"Synthesized rule from {len(episodic_memories)} episodes: Always validate input."
        
        procedural_mem = MemoryEntry(
            memory_type=MemoryType.PROCEDURAL,
            owner_id="system-consolidator",
            tenant_id=episodic_memories[0].tenant_id if episodic_memories else "global",
            content=rule_content,
            provenance=Provenance(
                created_by="ConsolidationEngine",
                source="Episodic Logs"
            )
        )
        
        self.indexer.add(procedural_mem)
        
        uams_events.emit(UAMSEvent(
            event_type=UAMSEventType.MEMORY_CONSOLIDATED,
            memory_id=procedural_mem.memory_id,
            tenant_id=procedural_mem.tenant_id
        ))
        
        return procedural_mem
