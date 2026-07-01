import logging
from .models import CandidatePlan, RiskAssessment

logger = logging.getLogger(__name__)

class RiskEvaluator:
    def __init__(self):
        pass

    def evaluate(self, plan: CandidatePlan) -> RiskAssessment:
        """Evaluates operational risk, security risk, cost impact, and user impact."""
        logger.info(f"Evaluating risk for plan {plan.plan_id}")
        
        # MOCK LOGIC: Risk heuristics based on action
        op_risk = "Low"
        sec_risk = "Low"
        user_impact = "None"
        
        if plan.action_name == "Rotate credentials":
            op_risk = "High"
            sec_risk = "High"
            user_impact = "High"
        elif plan.action_name == "Add worker":
            op_risk = "Medium"
            user_impact = "None"
        elif plan.action_name == "Delay low-priority jobs":
            op_risk = "Low"
            user_impact = "Low"
            
        return RiskAssessment(
            operational_risk=op_risk,
            security_risk=sec_risk,
            cost_impact=plan.cost_estimate,
            user_impact=user_impact,
            success_probability=plan.confidence
        )
