from .models import DecisionOutcome
from .events import adie_events, ADIEEvent, ADIEEventType

class ApprovalsManager:
    """Routes high-impact decisions to humans."""
    
    def check_approval_required(self, outcome: DecisionOutcome) -> bool:
        # Stub logic: auto-approve everything for structural sprint
        outcome.is_approved = True
        
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.DECISION_APPROVED,
            tenant_id=outcome.tenant_id,
            decision_id=outcome.decision_id
        ))
        
        return False
