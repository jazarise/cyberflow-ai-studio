from .models import KnowledgeSource
from .events import fkn_events, FKNEvent, FKNEventType

class GovernanceManager:
    """Enforces tenant isolation for federated queries."""
    
    def can_query(self, source: KnowledgeSource, tenant_id: str) -> bool:
        if source.tenant_id == "global" or source.tenant_id == tenant_id:
            return True
            
        fkn_events.emit(FKNEvent(
            event_type=FKNEventType.ACCESS_DENIED,
            source_id=source.source_id,
            tenant_id=tenant_id,
            payload={"reason": "Tenant isolation violation in federation."}
        ))
        return False
