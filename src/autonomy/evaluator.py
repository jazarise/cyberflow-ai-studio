import logging
from .models import AutonomousDecision, ExecutionResult
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class OutcomeEvaluator:
    def __init__(self):
        pass

    def evaluate(self, decision: AutonomousDecision, execution_result: ExecutionResult) -> dict:
        """Evaluates the outcome of an executed decision against expected impacts."""
        logger.info(f"Evaluating outcome for decision {decision.decision_id}")
        
        # MOCK LOGIC: Heuristic outcome evaluation
        matched_expectations = False
        if execution_result.success:
            matched_expectations = True
            
        metrics_impact = {
             "expected": decision.plan.estimated_impact,
             "actual_success": execution_result.success,
             "rollback_occurred": execution_result.rollback_executed
        }
        
        autonomy_events.emit(AutonomyEvent(
            event_type=AutonomyEventType.OUTCOME_EVALUATED,
            tenant_id=decision.tenant_id,
            decision_id=decision.decision_id,
            action=decision.action_type,
            payload={"metrics_impact": metrics_impact, "matched_expectations": matched_expectations}
        ))
        
        return metrics_impact
