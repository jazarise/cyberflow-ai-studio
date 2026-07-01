from .models import Alternative, DecisionContext
from .events import adie_events, ADIEEvent, ADIEEventType

class GovernanceEnforcer:
    """Checks decisions against tenant budgets and policies."""
    
    def validate(self, context: DecisionContext, alternative: Alternative) -> bool:
        if alternative.estimated_cost > context.budget:
            adie_events.emit(ADIEEvent(
                event_type=ADIEEventType.POLICY_BLOCKED,
                tenant_id=context.tenant_id,
                payload={
                    "reason": "Budget Exceeded",
                    "alternative_id": alternative.alternative_id,
                    "cost": alternative.estimated_cost,
                    "budget": context.budget
                }
            ))
            return False
        return True
