from typing import List, Optional
from .registry import ServiceRegistry
from .models import ServiceRegistration
from .events import aecp_events, AECPEvent, AECPEventType

class CapabilityDiscovery:
    """Discovers which service can handle a specific capability."""
    
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        
    def find_provider(self, capability_name: str) -> Optional[ServiceRegistration]:
        for service in self.registry.list_services():
            for cap in service.capabilities:
                if cap.name == capability_name:
                    aecp_events.emit(AECPEvent(
                        event_type=AECPEventType.CAPABILITY_DISCOVERED,
                        service_id=service.service_id,
                        capability=capability_name
                    ))
                    return service
        return None
