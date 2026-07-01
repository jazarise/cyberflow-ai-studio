import logging
from .models import OptimizationPlan, ApprovalState
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class OptimizationExecutor:
    """Safely executes approved optimizations."""
    
    def execute(self, plan: OptimizationPlan) -> bool:
        if plan.approval_state not in [ApprovalState.APPROVED, ApprovalState.AUTO_APPROVED]:
            logger.warning(f"Attempted to execute unapproved plan {plan.plan_id}")
            return False
            
        logger.info(f"Executing optimization: {plan.action_type}")
        
        # MOCK EXECUTION
        success = True
        if plan.action_type == "FORCE_FAIL_TEST":
            success = False
            
        if success:
            aoe_events.emit(AOEEvent(
                event_type=AOEEventType.OPTIMIZATION_EXECUTED,
                optimization_id=plan.plan_id,
                target_component=plan.target_component
            ))
            return True
        else:
            aoe_events.emit(AOEEvent(
                event_type=AOEEventType.EXECUTION_FAILED,
                optimization_id=plan.plan_id,
                payload={"error": "Mock execution failed"}
            ))
            return False
