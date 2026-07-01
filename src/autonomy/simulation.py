import logging
import random
from typing import Optional
from .models import CandidatePlan, SimulationResult, PlatformState
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class SimulationEngine:
    def __init__(self):
        pass

    def simulate(self, plan: CandidatePlan, state: PlatformState) -> Optional[SimulationResult]:
        """Optionally simulates actions before execution."""
        logger.info(f"Running simulation for plan {plan.plan_id}")
        
        # MOCK LOGIC: Simulate outcomes
        success_prob = plan.confidence * 0.9 # Simulation introduces slight uncertainty
        predicted_outcome = f"Expected to {plan.estimated_impact.lower()}"
        side_effects = []
        
        if plan.action_name == "Add worker":
            resource_consumption = {"compute": 1.0, "cost": plan.cost_estimate}
            side_effects.append("Increased cloud spend")
        elif plan.action_name == "Delay low-priority jobs":
            resource_consumption = {"compute": 0.0, "cost": 0.0}
            side_effects.append("SLA breach for low-priority tenants")
        elif plan.action_name == "Rotate credentials":
            resource_consumption = {"compute": 0.1, "cost": 0.0}
            side_effects.append("Brief API downtime during rotation")
            success_prob = 0.5 # High risk of failure
        else:
            resource_consumption = {}
            
        is_success = success_prob > 0.6
        
        result = SimulationResult(
            plan_id=plan.plan_id,
            predicted_outcome=predicted_outcome,
            confidence_interval=(success_prob - 0.1, success_prob + 0.1),
            resource_consumption=resource_consumption,
            side_effects=side_effects,
            success_probability=success_prob,
            recommendation="PROCEED" if is_success else "ABORT"
        )
        
        event_type = AutonomyEventType.SIMULATION_COMPLETED if is_success else AutonomyEventType.SIMULATION_FAILED
        
        autonomy_events.emit(AutonomyEvent(
            event_type=event_type,
            action=plan.action_name,
            payload={"recommendation": result.recommendation, "success_probability": success_prob}
        ))
        
        return result
