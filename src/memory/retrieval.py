import math
from typing import List, Optional
from .models import MemoryQuery, MemoryEntry
from .indexing import MemoryIndexer
from .embeddings import EmbeddingsGenerator
from .events import uams_events, UAMSEvent, UAMSEventType

class RetrievalEngine:
    """Fetches memories via semantic similarity and keyword matching."""
    
    def __init__(self, indexer: MemoryIndexer, embedder: EmbeddingsGenerator):
        self.indexer = indexer
        self.embedder = embedder
        
    def cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        dot = sum(a*b for a,b in zip(v1, v2))
        norm1 = math.sqrt(sum(a*a for a in v1))
        norm2 = math.sqrt(sum(b*b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def retrieve(self, query: MemoryQuery) -> List[MemoryEntry]:
        results = []
        all_memories = self.indexer.get_all()
        
        # We need a query embedding if semantic search is requested
        query_emb = None
        if query.semantic_query:
            query_emb = self.embedder.generate(query.semantic_query)
            
        for mem in all_memories:
            # Enforce Tenant Isolation at the query level as a secondary safety check
            if mem.tenant_id != query.tenant_id:
                continue
                
            if query.memory_type and mem.memory_type != query.memory_type:
                continue
                
            if query.owner_id and mem.owner_id != query.owner_id:
                continue
                
            # Score
            score = 1.0
            if query_emb and mem.embedding:
                score = self.cosine_similarity(query_emb, mem.embedding)
                
            if score > 0.8: # Arbitrary threshold
                results.append((score, mem))
                
        # Sort by score descending and take limit
        results.sort(key=lambda x: x[0], reverse=True)
        final_list = [r[1] for r in results[:query.limit]]
        
        uams_events.emit(UAMSEvent(
            event_type=UAMSEventType.MEMORY_RETRIEVED,
            tenant_id=query.tenant_id,
            payload={"hits": len(final_list)}
        ))
        
        return final_list
