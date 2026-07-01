from .models import ExecutionPlan, RiskAssessment

class RiskAssessor:
    """Scans the DAG for single points of failure."""
    
    def evaluate(self, plan: ExecutionPlan):
        # Stub logic
        if len(plan.nodes) > 2:
            plan.risks.append(RiskAssessment(
                description="High dependency chain may bottleneck.",
                probability=0.3,
                impact="High",
                mitigation="Allocate fallback agents."
            ))
