from .models import DecisionContext
from .events import adie_events, ADIEEvent, ADIEEventType

class ContextCollector:
    """Gathers context from across the platform."""
    
    def collect(self, goal: str, tenant_id: str, budget: float = 100.0) -> DecisionContext:
        ctx = DecisionContext(
            goal=goal,
            tenant_id=tenant_id,
            budget=budget,
            constraints={"max_latency_ms": 5000.0},
            preferences={"cost_weight": 0.6, "latency_weight": 0.4}
        )
        
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.CONTEXT_COLLECTED,
            tenant_id=tenant_id
        ))
        
        return ctx
