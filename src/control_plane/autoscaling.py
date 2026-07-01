from .events import eacp_events, EACPEvent, EACPEventType
from .models import AutoscalingAction

class Autoscaler:
    """Scales up/down based on telemetry."""
    
    def trigger_scale(self, resource_id: str, action: AutoscalingAction):
        if action == AutoscalingAction.NO_ACTION:
            return
            
        eacp_events.emit(EACPEvent(
            event_type=EACPEventType.AUTONOMOUS_ACTION_STARTED,
            resource_id=resource_id,
            payload={"action": action}
        ))
