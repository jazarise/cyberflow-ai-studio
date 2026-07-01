import logging
from .models import ActionRequest, ServiceRegistration
from .events import aecp_events, AECPEvent, AECPEventType

logger = logging.getLogger(__name__)

class ExecutionEngine:
    """Dispatches the action payload to the routed service endpoint."""
    
    def execute(self, request: ActionRequest, service: ServiceRegistration) -> bool:
        logger.info(f"Executing {request.capability_name} on {service.service_id}")
        
        # Mocking network call
        success = True
        
        if success:
            aecp_events.emit(AECPEvent(
                event_type=AECPEventType.ACTION_EXECUTED,
                action=request.action_id,
                capability=request.capability_name,
                service_id=service.service_id
            ))
            return True
        return False
