from .events import eacp_events, EACPEvent, EACPEventType

class SecurityManager:
    """Enforces ABAC/RBAC and flags violations."""
    
    def validate_action(self, action_id: str, tenant_id: str) -> bool:
        # Stub logic: block if tenant is "unauthorized_tenant"
        if tenant_id == "unauthorized_tenant":
            eacp_events.emit(EACPEvent(
                event_type=EACPEventType.SECURITY_POLICY_BLOCKED,
                tenant_id=tenant_id,
                payload={"action_id": action_id}
            ))
            return False
        return True
