from .models import ExecutionPlan, PlanState
from .goal_analyzer import GoalAnalyzer
from .decomposer import GoalDecomposer
from .dependency_graph import DependencyGraph
from .validator import PlanValidator
from .risk import RiskAssessor
from .replanner import Replanner
from .events import ape_events, APEEvent, APEEventType

class AutonomousPlanner:
    """Orchestrates the entire planning lifecycle."""
    
    def __init__(self):
        self.analyzer = GoalAnalyzer()
        self.decomposer = GoalDecomposer()
        self.graph = DependencyGraph()
        self.validator = PlanValidator(self.graph)
        self.risk_assessor = RiskAssessor()
        self.replanner = Replanner()
        
    def generate_plan(self, goal_description: str, tenant_id: str) -> ExecutionPlan:
        plan = ExecutionPlan(goal_id="g123", tenant_id=tenant_id)
        
        ape_events.emit(APEEvent(
            event_type=APEEventType.GOAL_RECEIVED,
            tenant_id=tenant_id
        ))
        
        # Decompose
        self.decomposer.decompose(plan, goal_description)
        
        # Validate Graph
        is_valid = self.validator.validate(plan)
        if not is_valid:
            return plan # State will be FAILED
            
        # Assess Risks
        self.risk_assessor.evaluate(plan)
        
        ape_events.emit(APEEvent(
            event_type=APEEventType.PLAN_CREATED,
            plan_id=plan.plan_id,
            tenant_id=tenant_id
        ))
        
        return plan
        
    def handle_failure(self, plan: ExecutionPlan, failed_node_id: str):
        self.replanner.handle_node_failure(plan, failed_node_id)
