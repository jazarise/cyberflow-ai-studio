from typing import List, Dict
from .models import OptimizationPlan, ApprovalState

class RecommendationQueue:
    """Manages plans that require human approval."""
    
    def __init__(self):
        self.queue: Dict[str, OptimizationPlan] = {}
        
    def add_to_queue(self, plan: OptimizationPlan):
        if plan.approval_state == ApprovalState.PENDING:
            self.queue[plan.plan_id] = plan
            
    def get_pending(self) -> List[OptimizationPlan]:
        return list(self.queue.values())
        
    def approve(self, plan_id: str):
        if plan_id in self.queue:
            self.queue[plan_id].approval_state = ApprovalState.APPROVED
            
    def reject(self, plan_id: str):
        if plan_id in self.queue:
            self.queue[plan_id].approval_state = ApprovalState.REJECTED
