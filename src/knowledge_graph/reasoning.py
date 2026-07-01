import logging
from typing import List, Optional, Tuple
from collections import deque
from .graph import KnowledgeGraphStore
from .models import Entity, Relationship

logger = logging.getLogger(__name__)

class GraphReasoningEngine:
    """Provides algorithmic graph traversal (e.g. shortest path)."""
    
    def __init__(self, graph: KnowledgeGraphStore):
        self.graph = graph

    def shortest_path(self, tenant_id: str, start_id: str, end_id: str) -> Optional[List[Entity]]:
        """Finds the shortest path between two entities using BFS."""
        
        if tenant_id not in self.graph.nodes:
            return None
            
        if start_id not in self.graph.nodes[tenant_id] or end_id not in self.graph.nodes[tenant_id]:
            return None
            
        queue = deque([(start_id, [self.graph.nodes[tenant_id][start_id]])])
        visited = set([start_id])
        
        while queue:
            curr_id, path = queue.popleft()
            
            if curr_id == end_id:
                return path
                
            neighbors = self.graph.get_neighbors(tenant_id, curr_id)
            for rel, target_entity in neighbors:
                if target_entity.entity_id not in visited:
                    visited.add(target_entity.entity_id)
                    queue.append((target_entity.entity_id, path + [target_entity]))
                    
        return None
