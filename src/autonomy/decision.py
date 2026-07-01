import logging
from typing import List, Optional
from .models import Goal, CandidatePlan, ReasoningOutput, AutonomousDecision, DecisionStatus, ExecutionMode, ConfidenceLevel

logger = logging.getLogger(__name__)

class DecisionMaker:
    def __init__(self):
        pass

    def select_best_decision(self, tenant_id: str, goal: Goal, plans: List[CandidatePlan], reasonings: List[ReasoningOutput], execution_mode: ExecutionMode) -> Optional[AutonomousDecision]:
        """Selects the best plan to execute based on reasoning and returns an AutonomousDecision."""
        if not plans or not reasonings:
            return None
            
        # Combine plan and reasoning
        combined = list(zip(plans, reasonings))
        
        # Filter out denied plans
        allowed = [p for p in combined if p[1].policy.is_allowed]
        if not allowed:
            logger.warning("No allowed plans found after policy evaluation.")
            return None
            
        # Sort by confidence score (descending)
        allowed.sort(key=lambda x: x[1].final_confidence_score, reverse=True)
        
        best_plan, best_reasoning = allowed[0]
        
        # Determine initial status based on execution mode, policy, and confidence
        status = DecisionStatus.PENDING_REVIEW
        
        if execution_mode == ExecutionMode.AUTONOMOUS:
            if not best_reasoning.policy.requires_approval and best_reasoning.final_confidence_level == ConfidenceLevel.HIGH:
                status = DecisionStatus.APPROVED
            else:
                status = DecisionStatus.PENDING_REVIEW # Fallback to review if it doesn't meet strict criteria
        elif execution_mode == ExecutionMode.SEMI_AUTONOMOUS:
             if not best_reasoning.policy.requires_approval and best_reasoning.final_confidence_level in [ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM]:
                 status = DecisionStatus.APPROVED
             else:
                 status = DecisionStatus.PENDING_REVIEW
        elif execution_mode == ExecutionMode.ASSISTED:
            status = DecisionStatus.PENDING_REVIEW
        elif execution_mode == ExecutionMode.MANUAL:
            status = DecisionStatus.PENDING_REVIEW # Recommend only
            
        decision = AutonomousDecision(
            tenant_id=tenant_id,
            goal_id=goal.goal_id,
            action_type=best_plan.action_name,
            plan=best_plan,
            reasoning=best_reasoning,
            status=status,
            execution_mode=execution_mode
        )
        
        logger.info(f"Decision created for {best_plan.action_name} with status {status}")
        return decision
