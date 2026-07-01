from typing import Dict, List
from .models import ResourceNode
from .events import eacp_events, EACPEvent, EACPEventType

class PlatformRegistry:
    """Inventory database for all running components."""
    
    def __init__(self):
        self.nodes: Dict[str, ResourceNode] = {}
        
    def register(self, node: ResourceNode):
        self.nodes[node.resource_id] = node
        
        eacp_events.emit(EACPEvent(
            event_type=EACPEventType.RESOURCE_REGISTERED,
            resource_id=node.resource_id,
            tenant_id=node.tenant_id,
            payload={"type": node.type}
        ))
        
    def get_node(self, resource_id: str) -> ResourceNode:
        return self.nodes.get(resource_id)
        
    def get_all(self) -> List[ResourceNode]:
        return list(self.nodes.values())
