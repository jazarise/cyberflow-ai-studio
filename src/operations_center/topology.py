from typing import Dict, List
from .models import TopologyNode

class TopologyManager:
    """Maintains the service dependency graph."""
    
    def __init__(self):
        self.nodes: Dict[str, TopologyNode] = {}
        
    def add_node(self, service_id: str, dependencies: List[str] = None):
        self.nodes[service_id] = TopologyNode(service_id=service_id, dependencies=dependencies or [])
        
    def get_downstream(self, target_service_id: str) -> List[str]:
        downstream = []
        for service_id, node in self.nodes.items():
            if target_service_id in node.dependencies:
                downstream.append(service_id)
        return downstream
        
    def get_upstream(self, source_service_id: str) -> List[str]:
        if source_service_id in self.nodes:
            return self.nodes[source_service_id].dependencies
        return []
