from typing import List, Dict
from .models import LineageNode, LineageEdge
from .events import edp_events, EDPEvent, EDPEventType

class LineageTracker:
    """Maintains a directed graph of data provenance."""
    
    def __init__(self):
        self.nodes: Dict[str, LineageNode] = {}
        self.edges: List[LineageEdge] = []
        
    def add_node(self, node: LineageNode):
        self.nodes[node.node_id] = node
        
    def add_edge(self, source_id: str, target_id: str, transformation_type: str = "read"):
        edge = LineageEdge(source_id=source_id, target_id=target_id, transformation_type=transformation_type)
        self.edges.append(edge)
        
        edp_events.emit(EDPEvent(
            event_type=EDPEventType.LINEAGE_UPDATED,
            payload={"source": source_id, "target": target_id}
        ))
        
    def get_upstream(self, node_id: str) -> List[LineageNode]:
        upstream_ids = [edge.source_id for edge in self.edges if edge.target_id == node_id]
        return [self.nodes[n_id] for n_id in upstream_ids if n_id in self.nodes]
        
    def get_downstream(self, node_id: str) -> List[LineageNode]:
        downstream_ids = [edge.target_id for edge in self.edges if edge.source_id == node_id]
        return [self.nodes[n_id] for n_id in downstream_ids if n_id in self.nodes]
