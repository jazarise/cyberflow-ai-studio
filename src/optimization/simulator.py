import logging
from typing import Dict, Any
from .models import OptimizationPlan
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class TwinSimulator:
    """Uses the Digital Twin (Sprint 4.2) to simulate optimization outcomes."""
    
    def simulate(self, plan: OptimizationPlan) -> Dict[str, Any]:
        """Mocks simulation against Digital Twin."""
        logger.info(f"Simulating plan {plan.plan_id} in Digital Twin...")
        
        # MOCK Simulation Results
        success_prob = 0.95
        cost_savings = 0.0
        
        if plan.action_type == "UPDATE_ROUTING_POLICY":
            cost_savings = 25.0 # save $25
        elif plan.action_type == "TUNE_CACHE_PARAMETERS":
            cost_savings = 5.0
            
        plan.confidence_score = success_prob
        
        aoe_events.emit(AOEEvent(
            event_type=AOEEventType.SIMULATION_COMPLETED,
            optimization_id=plan.plan_id,
            confidence=success_prob,
            payload={"cost_savings_usd": cost_savings}
        ))
        
        return {
            "success_probability": success_prob,
            "cost_savings_usd": cost_savings
        }
