import logging
from typing import Dict, Any, List
from .graph import KnowledgeGraphStore
from .models import GraphQuery

logger = logging.getLogger(__name__)

class GraphRAGEngine:
    """Enriches LLM context by pulling neighbor data from the Graph."""
    
    def __init__(self, graph: KnowledgeGraphStore):
        self.graph = graph
        
    def retrieve_context(self, tenant_id: str, query: GraphQuery) -> Dict[str, Any]:
        """Expands outwards from a root node to fetch related context."""
        
        logger.info(f"GraphRAG Context retrieval for {query.root_entity_id} at depth {query.max_depth}")
        
        # In a real system, we'd do a BFS up to max_depth. For MVP, we'll do 1 hop.
        root_node = self.graph.nodes.get(tenant_id, {}).get(query.root_entity_id)
        if not root_node:
            return {"error": "Root node not found."}
            
        neighbors = self.graph.get_neighbors(tenant_id, root_node.entity_id)
        
        context_payload = {
            "root_entity": root_node.model_dump(),
            "related_entities": []
        }
        
        for rel, target in neighbors:
            if query.edge_types and rel.type not in query.edge_types:
                continue
                
            context_payload["related_entities"].append({
                "relationship": rel.type,
                "target_entity": target.model_dump()
            })
            
        return context_payload
