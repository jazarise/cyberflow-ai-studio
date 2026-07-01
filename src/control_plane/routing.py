from typing import Optional
from .capabilities import CapabilityDiscovery
from .models import ActionRequest, ServiceRegistration
from .events import aecp_events, AECPEvent, AECPEventType

class Router:
    """Routes an action to the appropriate service endpoint."""
    
    def __init__(self, discovery: CapabilityDiscovery):
        self.discovery = discovery
        
    def route(self, request: ActionRequest) -> Optional[ServiceRegistration]:
        provider = self.discovery.find_provider(request.capability_name)
        if not provider:
            aecp_events.emit(AECPEvent(
                event_type=AECPEventType.ROUTING_FAILED,
                action=request.action_id,
                capability=request.capability_name,
                payload={"reason": "No provider registered for capability."}
            ))
            return None
            
        return provider
