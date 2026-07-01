import logging
from .models import AutonomousDecision, Explanation

logger = logging.getLogger(__name__)

class Explainer:
    def __init__(self):
        pass

    def generate_explanation(self, decision: AutonomousDecision) -> Explanation:
        """Generates a human-readable explanation for the autonomous decision."""
        
        reason = f"Action '{decision.action_type}' was selected to address goal '{decision.goal_id}'."
        if decision.reasoning.simulation:
             reason += f" Simulation recommended {decision.reasoning.simulation.recommendation}."
             
        explanation = Explanation(
            decision_id=decision.decision_id,
            reason=reason,
            expected_improvement=decision.plan.estimated_impact,
            policy_reference=decision.reasoning.policy.policy_reference,
            assumptions=[
                f"Confidence is {decision.reasoning.final_confidence_level.value} ({decision.reasoning.final_confidence_score:.1f}%)",
                f"Operational risk is {decision.reasoning.risk.operational_risk}"
            ],
            data_used={
                "cost_estimate": decision.plan.cost_estimate,
                "required_permissions": decision.plan.required_permissions
            }
        )
        
        logger.info(f"Explanation generated for decision {decision.decision_id}")
        return explanation
