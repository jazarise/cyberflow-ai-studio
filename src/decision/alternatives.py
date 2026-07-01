from typing import List
from .models import DecisionContext, Alternative, RiskProfile
from .events import adie_events, ADIEEvent, ADIEEventType

class AlternativeGenerator:
    """Generates multiple candidate strategies."""
    
    def generate(self, context: DecisionContext) -> List[Alternative]:
        # Stub deterministic alternatives for testing
        alt_a = Alternative(
            name="Fast/Expensive",
            description="Uses premium model tier.",
            estimated_cost=5.0,
            estimated_latency_ms=200.0,
            risk_profile=RiskProfile(
                success_probability=0.99,
                financial_impact=5.0,
                sla_impact="None",
                compliance_risk="Low"
            )
        )
        
        alt_b = Alternative(
            name="Balanced",
            description="Uses standard model tier.",
            estimated_cost=2.0,
            estimated_latency_ms=1000.0,
            risk_profile=RiskProfile(
                success_probability=0.95,
                financial_impact=2.0,
                sla_impact="None",
                compliance_risk="Low"
            )
        )
        
        alt_c = Alternative(
            name="Slow/Cheap",
            description="Uses local SLM.",
            estimated_cost=0.1,
            estimated_latency_ms=4500.0,
            risk_profile=RiskProfile(
                success_probability=0.85,
                financial_impact=0.1,
                sla_impact="High",
                compliance_risk="None"
            )
        )
        
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.ALTERNATIVES_GENERATED,
            tenant_id=context.tenant_id,
            payload={"count": 3}
        ))
        
        return [alt_a, alt_b, alt_c]
