import logging
from typing import List
from .models import OptimizationOpportunity, OptimizationPlan
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class Optimizer:
    """Generates candidate optimization plans to address opportunities."""
    
    def generate_plans(self, opp: OptimizationOpportunity) -> List[OptimizationPlan]:
        plans = []
        if opp.target_component == "ai_model_hub":
            plan = OptimizationPlan(
                opportunity_id=opp.opportunity_id,
                action_type="UPDATE_ROUTING_POLICY",
                target_component="ai_model_hub",
                parameters={"force_lower_cost_model": True},
                expected_benefit="Route documentation summaries to a lower-cost model.",
                estimated_cost_usd=0.0,
                risk_level="MEDIUM",
                rollback_strategy="RESTORE_PREVIOUS_ROUTING_CONFIG"
            )
            plans.append(plan)
            
        elif opp.target_component == "cache_manager":
            plan = OptimizationPlan(
                opportunity_id=opp.opportunity_id,
                action_type="TUNE_CACHE_PARAMETERS",
                target_component="cache_manager",
                parameters={"enable_semantic_caching": True},
                expected_benefit="Increase cache hit rate by relaxing exact match constraints.",
                estimated_cost_usd=0.0,
                risk_level="LOW",
                rollback_strategy="DISABLE_SEMANTIC_CACHING"
            )
            plans.append(plan)
            
        for plan in plans:
            aoe_events.emit(AOEEvent(
                event_type=AOEEventType.PLAN_GENERATED,
                optimization_id=plan.plan_id,
                target_component=plan.target_component,
                payload={"action": plan.action_type}
            ))
            
        return plans
