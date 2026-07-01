import logging
from .models import OptimizationPlan
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class RollbackManager:
    """Reverts changes if execution fails or negatively impacts metrics."""
    
    def rollback(self, plan: OptimizationPlan):
        logger.warning(f"Rolling back plan {plan.plan_id} via strategy: {plan.rollback_strategy}")
        # MOCK ROLLBACK LOGIC
        aoe_events.emit(AOEEvent(
            event_type=AOEEventType.ROLLBACK_COMPLETED,
            optimization_id=plan.plan_id,
            target_component=plan.target_component
        ))
