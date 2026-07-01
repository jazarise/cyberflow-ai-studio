from typing import List, Dict
from .models import SearchResult
from .indexing import IndexingEngine

class SearchEngine:
    def __init__(self, index: IndexingEngine):
        self.index = index
        
    def search(self, query_tags: List[str], top_k: int = 3) -> List[SearchResult]:
        scores: Dict[str, float] = {}
        
        # Simple TF/overlap scoring
        for tag in query_tags:
            tag_lower = tag.lower()
            if tag_lower in self.index.inverted_index:
                for entry_id in self.index.inverted_index[tag_lower]:
                    scores[entry_id] = scores.get(entry_id, 0.0) + 1.0
                    
        # Convert to results
        results = []
        for entry_id, score in scores.items():
            entry = self.index.document_store.get(entry_id)
            if entry:
                results.append(SearchResult(entry=entry, score=score))
                
        # Sort by score descending
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]
