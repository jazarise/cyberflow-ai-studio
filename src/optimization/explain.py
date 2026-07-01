from .models import OptimizationPlan, OptimizationOutcome

class ExplainabilityEngine:
    """Generates human-readable justification for the optimization."""
    
    def generate_explanation(self, plan: OptimizationPlan, outcome: OptimizationOutcome) -> str:
        explanation = f"Optimization: {plan.action_type}\n"
        explanation += f"Target: {plan.target_component}\n"
        explanation += f"Reason: {plan.expected_benefit}\n"
        explanation += f"Result: {outcome.actual_impact}\n"
        if outcome.cost_savings_usd > 0:
            explanation += f"Cost Savings: ${outcome.cost_savings_usd:.2f}\n"
        return explanation
