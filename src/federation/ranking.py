from typing import List
from .models import KnowledgeResult

class Ranker:
    """Merges and ranks results based on relevance and trust."""
    
    def rank(self, results: List[KnowledgeResult]) -> List[KnowledgeResult]:
        # Sort by combination of result score and source trust (confidence)
        results.sort(key=lambda r: r.score * r.provenance.confidence, reverse=True)
        return results
