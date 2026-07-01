import logging
from .models import OptimizationPlan, OptimizationCategory, ApprovalState
from .policies import OptimizationPolicyEngine
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class PlanValidator:
    """Validates plans against policies."""
    
    def __init__(self, policy_engine: OptimizationPolicyEngine):
        self.policy_engine = policy_engine
        
    def validate(self, plan: OptimizationPlan) -> bool:
        category = self.policy_engine.categorize_plan(plan)
        plan.category = category
        
        if category == OptimizationCategory.DENIED:
            logger.warning(f"Plan {plan.plan_id} denied by policy.")
            plan.approval_state = ApprovalState.REJECTED
            aoe_events.emit(AOEEvent(
                event_type=AOEEventType.OPTIMIZATION_REJECTED,
                optimization_id=plan.plan_id,
                payload={"reason": "Policy denied action."}
            ))
            return False
            
        if category == OptimizationCategory.AUTO_APPROVE:
            plan.approval_state = ApprovalState.AUTO_APPROVED
            aoe_events.emit(AOEEvent(
                event_type=AOEEventType.POLICY_APPROVED,
                optimization_id=plan.plan_id,
                payload={"auto_approved": True}
            ))
            
        return True
