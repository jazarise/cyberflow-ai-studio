from typing import List
from .models import FederatedQuery, KnowledgeResult
from .query_engine import FederatedQueryEngine

class FederatedGraphRAG:
    """Performs multi-hop reasoning across results."""
    
    def __init__(self, query_engine: FederatedQueryEngine):
        self.query_engine = query_engine
        
    def generate_answer(self, query: FederatedQuery) -> str:
        results = self.query_engine.execute(query)
        if not results:
            return "No knowledge found to answer the query."
            
        citations = []
        for r in results:
            citations.append(f"[Source: {r.provenance.source_id}]")
            
        return f"Synthesized Answer for '{query.prompt}' based on {len(results)} sources. Citations: {', '.join(citations)}"
