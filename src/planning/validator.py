from .models import ExecutionPlan, PlanState
from .dependency_graph import DependencyGraph
from .events import ape_events, APEEvent, APEEventType

class PlanValidator:
    """Ensures the DAG is valid and cycle-free."""
    
    def __init__(self, graph_manager: DependencyGraph):
        self.graph_manager = graph_manager
        
    def validate(self, plan: ExecutionPlan) -> bool:
        plan.state = PlanState.VALIDATING
        
        sorted_nodes = self.graph_manager.get_topological_sort(plan)
        if not sorted_nodes:
            plan.state = PlanState.FAILED
            ape_events.emit(APEEvent(
                event_type=APEEventType.DEPENDENCY_CYCLE_DETECTED,
                plan_id=plan.plan_id,
                tenant_id=plan.tenant_id
            ))
            return False
            
        plan.state = PlanState.APPROVED
        ape_events.emit(APEEvent(
            event_type=APEEventType.PLAN_APPROVED,
            plan_id=plan.plan_id,
            tenant_id=plan.tenant_id
        ))
        return True
