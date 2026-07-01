import logging
from typing import Optional, List, Dict, Any

from .models import ExecutionMode, AutonomousDecision
from .state import PlatformStateCollector
from .goals import GoalManager
from .planner import WorkflowPlanner
from .reasoning import ReasoningEngine
from .decision import DecisionMaker
from .explain import Explainer
from .approvals import ApprovalManager
from .execution import ExecutionEngine
from .evaluator import OutcomeEvaluator
from .memory import AutonomyMemory

logger = logging.getLogger(__name__)

class AutonomousDecisionEngine:
    """The main facade for the Autonomous Decision Engine (ADE)."""
    
    def __init__(self, execution_mode: ExecutionMode = ExecutionMode.SEMI_AUTONOMOUS):
        self.execution_mode = execution_mode
        self.state_collector = PlatformStateCollector()
        self.goal_manager = GoalManager()
        self.planner = WorkflowPlanner()
        self.reasoning = ReasoningEngine()
        self.decision_maker = DecisionMaker()
        self.explainer = Explainer()
        self.approvals = ApprovalManager()
        self.executor = ExecutionEngine()
        self.evaluator = OutcomeEvaluator()
        self.memory = AutonomyMemory()

    def evaluate_platform_state(self):
        """Pipeline entrypoint: Evaluates platform state and makes decisions if needed."""
        logger.info("ADE evaluating platform state...")
        
        # 1. State Collector
        state = self.state_collector.collect_state()
        
        # 2. Situation Analysis & Goal Selection (Triggered inside collect_state -> GoalManager via events in real implementation)
        # For synchronous flow here:
        situations = self._detect_situations(state)
        
        for situation in situations:
             goal = self.goal_manager.select_goal_for_situation(situation, state)
             if goal:
                 self.process_goal(goal, state)

    def process_goal(self, goal: Any, state: Any) -> Optional[AutonomousDecision]:
         # 3. Plan Generation
         plans = self.planner.plan(goal)
         
         if not plans:
             logger.warning(f"No plans generated for goal {goal.goal_id}")
             return None
             
         # 4-6. Risk & Policy Evaluation, Simulation (Reasoning Engine)
         reasonings = self.reasoning.evaluate_plans(plans, state)
         
         # 7. Decision Making
         decision = self.decision_maker.select_best_decision(
             tenant_id=goal.tenant_id,
             goal=goal,
             plans=plans,
             reasonings=reasonings,
             execution_mode=self.execution_mode
         )
         
         if not decision:
             return None
             
         # 8. Explainability
         explanation = self.explainer.generate_explanation(decision)
         
         self.memory.record_decision(decision)
         
         # 9. Execution / Approvals
         if decision.status == "PENDING_REVIEW":
             self.approvals.request_approval(decision, explanation)
         elif decision.status == "APPROVED":
             exec_result = self.executor.execute(decision)
             
             # 10. Outcome Evaluation
             self.evaluator.evaluate(decision, exec_result)
             
         return decision

    def _detect_situations(self, state: Any) -> List[str]:
        # Sync duplicate of state.py logic just to drive the pipeline for this example
        situations = []
        if state.queue_depth.get("render_queue", 0) > 100:
            situations.append("High render queue depth")
        if state.failed_jobs_count > 0:
            situations.append("Failed jobs detected")
        if state.security_alerts:
            situations.append("Security alerts active")
        return situations
        
    def get_approval_manager(self) -> ApprovalManager:
        return self.approvals
