from typing import Dict, Any
from .engine import OptimizationEngine

class OptimizationDashboard:
    def __init__(self, engine: OptimizationEngine):
        self.engine = engine
        
    def get_summary(self) -> Dict[str, Any]:
        total_savings = sum(outcome.cost_savings_usd for _, outcome, _ in self.engine.history)
        return {
            "pending_approvals": len(self.engine.queue.get_pending()),
            "optimizations_executed": len(self.engine.history),
            "total_cost_savings": total_savings
        }
