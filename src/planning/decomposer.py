from .models import ExecutionPlan, PlanNode
from .events import ape_events, APEEvent, APEEventType

class GoalDecomposer:
    """Breaks down a goal into a series of interconnected PlanNodes."""
    
    def decompose(self, plan: ExecutionPlan, goal_description: str):
        # Stub logic: generate a generic 3-step DAG for testing
        node_a = PlanNode(name="Research", capability_required="Research")
        node_b = PlanNode(name="Draft", capability_required="Write", dependencies=[node_a.node_id])
        node_c = PlanNode(name="Review", capability_required="QA", dependencies=[node_b.node_id])
        
        plan.nodes[node_a.node_id] = node_a
        plan.nodes[node_b.node_id] = node_b
        plan.nodes[node_c.node_id] = node_c
        
        ape_events.emit(APEEvent(
            event_type=APEEventType.TASK_DECOMPOSED,
            plan_id=plan.plan_id,
            goal_id=plan.goal_id,
            tenant_id=plan.tenant_id
        ))
