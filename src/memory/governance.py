from .events import uams_events, UAMSEvent, UAMSEventType

class GovernanceEnforcer:
    """Blocks cross-tenant memory access requests."""
    
    def validate_access(self, requesting_tenant_id: str, memory_tenant_id: str) -> bool:
        if requesting_tenant_id != memory_tenant_id:
            uams_events.emit(UAMSEvent(
                event_type=UAMSEventType.MEMORY_ACCESS_DENIED,
                tenant_id=requesting_tenant_id,
                payload={"target_tenant": memory_tenant_id}
            ))
            return False
        return True
