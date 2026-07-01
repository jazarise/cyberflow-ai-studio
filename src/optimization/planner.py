# The planner bridges the gap between ADE and Optimizer if needed.
# For AOE, the Optimizer handles plan generation. Planner acts as a high-level orchestrator.
from typing import List
from .models import OptimizationOpportunity, OptimizationPlan
from .optimizer import Optimizer

class OptimizationPlanner:
    def __init__(self, optimizer: Optimizer):
        self.optimizer = optimizer
        
    def formulate_plans(self, opportunities: List[OptimizationOpportunity]) -> List[OptimizationPlan]:
        all_plans = []
        for opp in opportunities:
            plans = self.optimizer.generate_plans(opp)
            all_plans.extend(plans)
        return all_plans
