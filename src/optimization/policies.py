from .models import OptimizationPlan, OptimizationCategory

class OptimizationPolicyEngine:
    """Categorizes optimization plans."""
    
    def __init__(self):
        self.auto_approve_actions = ["TUNE_CACHE_PARAMETERS", "BALANCE_QUEUES"]
        self.denied_actions = ["BYPASS_SECURITY", "DISABLE_AUDIT", "UPDATE_DB_CONFIG", "MODIFY_IAM"]
        
    def categorize_plan(self, plan: OptimizationPlan) -> OptimizationCategory:
        if plan.action_type in self.denied_actions:
            return OptimizationCategory.DENIED
            
        if plan.action_type in self.auto_approve_actions:
            return OptimizationCategory.AUTO_APPROVE
            
        return OptimizationCategory.REQUIRES_APPROVAL
