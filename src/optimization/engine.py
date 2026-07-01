import logging
from typing import Dict, Any
from .collector import TelemetryCollector
from .analyzer import PlatformAnalyzer
from .opportunities import OpportunityDetector
from .optimizer import Optimizer
from .planner import OptimizationPlanner
from .policies import OptimizationPolicyEngine
from .validator import PlanValidator
from .simulator import TwinSimulator
from .recommendations import RecommendationQueue
from .execution import OptimizationExecutor
from .rollback import RollbackManager
from .evaluator import OutcomeEvaluator
from .explain import ExplainabilityEngine
from .models import ApprovalState

logger = logging.getLogger(__name__)

class OptimizationEngine:
    """Core orchestrator for the AOE pipeline."""
    
    def __init__(self):
        self.collector = TelemetryCollector()
        self.analyzer = PlatformAnalyzer(self.collector)
        self.detector = OpportunityDetector(self.analyzer)
        self.optimizer = Optimizer()
        self.planner = OptimizationPlanner(self.optimizer)
        self.policy_engine = OptimizationPolicyEngine()
        self.validator = PlanValidator(self.policy_engine)
        self.simulator = TwinSimulator()
        self.queue = RecommendationQueue()
        self.executor = OptimizationExecutor()
        self.rollback = RollbackManager()
        self.evaluator = OutcomeEvaluator()
        self.explainer = ExplainabilityEngine()
        
        self.history = []

    def run_cycle(self):
        """Executes one full cycle of the AOE pipeline."""
        logger.info("Starting AOE cycle...")
        
        opportunities = self.detector.detect_opportunities()
        plans = self.planner.formulate_plans(opportunities)
        
        for plan in plans:
            # 1. Validate Policy
            if not self.validator.validate(plan):
                continue
                
            # 2. Simulate
            sim_result = self.simulator.simulate(plan)
            
            # 3. Handle Auto-Approve vs Manual
            if plan.approval_state == ApprovalState.AUTO_APPROVED:
                self._execute_and_evaluate(plan, sim_result)
            else:
                self.queue.add_to_queue(plan)
                
    def process_queue(self):
        """Executes plans that have been manually approved."""
        pending = self.queue.get_pending()
        for plan in pending:
            if plan.approval_state == ApprovalState.APPROVED:
                # Sim result was cached or re-simulated in a real system
                self._execute_and_evaluate(plan, {"cost_savings": plan.estimated_cost_usd})

    def _execute_and_evaluate(self, plan, sim_result):
        success = self.executor.execute(plan)
        if not success:
            self.rollback.rollback(plan)
            
        outcome = self.evaluator.evaluate(plan, success, sim_result)
        explanation = self.explainer.generate_explanation(plan, outcome)
        logger.info(f"Optimization Explained:\n{explanation}")
        self.history.append((plan, outcome, explanation))
