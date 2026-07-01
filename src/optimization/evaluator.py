from typing import Dict, Any
from .models import OptimizationPlan, OptimizationOutcome
from .events import aoe_events, AOEEvent, AOEEventType

class OutcomeEvaluator:
    """Measures actual outcomes against predicted outcomes."""
    
    def evaluate(self, plan: OptimizationPlan, success: bool, metrics: Dict[str, Any]) -> OptimizationOutcome:
        outcome = OptimizationOutcome(
            plan_id=plan.plan_id,
            success=success,
            actual_impact="Optimization executed successfully." if success else "Execution failed.",
            cost_savings_usd=metrics.get("cost_savings", 0.0) if success else 0.0,
            latency_change_ms=metrics.get("latency_change", 0.0) if success else 0.0
        )
        
        aoe_events.emit(AOEEvent(
            event_type=AOEEventType.OUTCOME_MEASURED,
            optimization_id=plan.plan_id,
            actual_impact=outcome.actual_impact,
            payload={"cost_savings_usd": outcome.cost_savings_usd}
        ))
        return outcome
