import logging
from typing import Dict, Any
from .models import AutonomousDecision, DecisionStatus, ExecutionResult
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class ExecutionEngine:
    def __init__(self):
        pass

    def execute(self, decision: AutonomousDecision) -> ExecutionResult:
        """Executes an approved autonomous decision."""
        if decision.status != DecisionStatus.APPROVED:
            logger.error(f"Cannot execute decision {decision.decision_id} with status {decision.status}")
            return ExecutionResult(decision_id=decision.decision_id, success=False)
            
        logger.info(f"Executing decision {decision.decision_id} (Action: {decision.action_type})")
        
        # MOCK LOGIC: Simulated execution based on action
        success = True
        outcome_data = {}
        
        if decision.action_type == "Add worker":
            outcome_data = {"new_worker_id": "worker-456", "status": "provisioned"}
        elif decision.action_type == "Rotate credentials":
            # Introduce a chance of failure for complex operations
            success = decision.reasoning.final_confidence_score > 60.0
            if not success:
                outcome_data = {"error": "Failed to update secret store"}
                
        result = ExecutionResult(
            decision_id=decision.decision_id,
            success=success,
            outcome_data=outcome_data
        )
        
        if success:
            decision.status = DecisionStatus.EXECUTED
            autonomy_events.emit(AutonomyEvent(
                event_type=AutonomyEventType.DECISION_EXECUTED,
                tenant_id=decision.tenant_id,
                decision_id=decision.decision_id,
                action=decision.action_type,
                payload=outcome_data
            ))
        else:
            decision.status = DecisionStatus.FAILED
            autonomy_events.emit(AutonomyEvent(
                event_type=AutonomyEventType.EXECUTION_FAILED,
                tenant_id=decision.tenant_id,
                decision_id=decision.decision_id,
                action=decision.action_type,
                payload=outcome_data
            ))
            # Trigger rollback
            self.rollback(decision)
            result.rollback_executed = True
            
        return result

    def rollback(self, decision: AutonomousDecision) -> bool:
        """Rolls back a failed execution."""
        logger.warning(f"Rolling back decision {decision.decision_id} using strategy: {decision.plan.rollback_strategy}")
        
        # MOCK LOGIC: Rollback
        decision.status = DecisionStatus.ROLLED_BACK
        
        autonomy_events.emit(AutonomyEvent(
            event_type=AutonomyEventType.ROLLBACK_COMPLETED,
            tenant_id=decision.tenant_id,
            decision_id=decision.decision_id,
            action=decision.action_type,
            payload={"strategy_used": decision.plan.rollback_strategy}
        ))
        
        return True
