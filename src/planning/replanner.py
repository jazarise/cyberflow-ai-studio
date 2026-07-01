from .models import ExecutionPlan, PlanState, NodeState
from .events import ape_events, APEEvent, APEEventType

class Replanner:
    """Dynamically restructures DAG on failure."""
    
    def handle_node_failure(self, plan: ExecutionPlan, failed_node_id: str):
        # Stub logic: just bump version and reset state
        plan.version += 1
        plan.state = PlanState.REPLANNED
        
        node = plan.nodes.get(failed_node_id)
        if node:
            node.state = NodeState.PENDING
            
        ape_events.emit(APEEvent(
            event_type=APEEventType.PLAN_REPLANNED,
            plan_id=plan.plan_id,
            tenant_id=plan.tenant_id,
            payload={"failed_node": failed_node_id, "new_version": plan.version}
        ))
