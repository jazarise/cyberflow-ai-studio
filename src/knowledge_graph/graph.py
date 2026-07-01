import logging
from typing import Dict, List, Optional
from .models import Entity, Relationship
from .events import graph_events, GraphEvent, GraphEventType

logger = logging.getLogger(__name__)

class KnowledgeGraphStore:
    """In-memory Graph engine for testing logic (mocks Neo4j/NetworkX)."""
    
    def __init__(self):
        # tenant_id -> entity_id -> Entity
        self.nodes: Dict[str, Dict[str, Entity]] = {}
        # tenant_id -> source_id -> list of Relationships
        self.edges: Dict[str, Dict[str, List[Relationship]]] = {}

    def add_node(self, entity: Entity):
        t_id = entity.tenant_id
        if t_id not in self.nodes:
            self.nodes[t_id] = {}
        self.nodes[t_id][entity.entity_id] = entity
        logger.debug(f"Added node: {entity.entity_id} ({entity.type}) for {t_id}")

    def add_edge(self, relationship: Relationship):
        t_id = relationship.tenant_id
        if t_id not in self.edges:
            self.edges[t_id] = {}
        if relationship.source_id not in self.edges[t_id]:
            self.edges[t_id][relationship.source_id] = []
            
        self.edges[t_id][relationship.source_id].append(relationship)
        logger.debug(f"Added edge: {relationship.source_id} -> {relationship.target_id} ({relationship.type})")

    def get_neighbors(self, tenant_id: str, entity_id: str) -> List[Tuple[Relationship, Entity]]:
        """Returns a list of (Relationship, TargetEntity) for a given node."""
        if tenant_id not in self.edges or entity_id not in self.edges[tenant_id]:
            return []
            
        neighbors = []
        for rel in self.edges[tenant_id][entity_id]:
            target_node = self.nodes.get(tenant_id, {}).get(rel.target_id)
            if target_node:
                neighbors.append((rel, target_node))
        return neighbors
