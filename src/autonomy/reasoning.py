import logging
from typing import List
from .models import CandidatePlan, ReasoningOutput, PlatformState
from .policies import PolicyEngine
from .risk import RiskEvaluator
from .confidence import ConfidenceEvaluator
from .simulation import SimulationEngine

logger = logging.getLogger(__name__)

class ReasoningEngine:
    def __init__(self):
        self.policy_engine = PolicyEngine()
        self.risk_evaluator = RiskEvaluator()
        self.confidence_evaluator = ConfidenceEvaluator()
        self.simulator = SimulationEngine()

    def evaluate_plans(self, plans: List[CandidatePlan], state: PlatformState, simulate: bool = True) -> List[ReasoningOutput]:
        """Evaluates all candidate plans and produces reasoning outputs."""
        reasoning_outputs = []
        
        for plan in plans:
            risk = self.risk_evaluator.evaluate(plan)
            policy_result = self.policy_engine.evaluate(plan)
            
            score, level = self.confidence_evaluator.evaluate(risk.success_probability, risk)
            
            sim_result = None
            if simulate and policy_result.is_allowed: # Don't simulate explicitly denied actions
                sim_result = self.simulator.simulate(plan, state)
                # Adjust confidence based on simulation
                if sim_result and sim_result.recommendation == "ABORT":
                    score = max(0.0, score - 30.0)
                    _, level = self.confidence_evaluator.evaluate(score / 100.0, risk) # Re-evaluate level

            reasoning = ReasoningOutput(
                plan_id=plan.plan_id,
                risk=risk,
                policy=policy_result,
                simulation=sim_result,
                final_confidence_score=score,
                final_confidence_level=level
            )
            reasoning_outputs.append(reasoning)
            
        return reasoning_outputs
