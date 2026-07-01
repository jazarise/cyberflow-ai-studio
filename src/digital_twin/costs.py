import logging
from .models import PlatformStateSnapshot, Forecast

logger = logging.getLogger(__name__)

class CostEstimator:
    """Forecasts operational costs based on twin state."""
    
    def __init__(self):
        pass

    def estimate_daily_cost(self, state: PlatformStateSnapshot) -> float:
        """Estimates total daily cost based on global metrics and resource footprints."""
        base_cost = state.global_metrics.get("total_daily_cost", 0.0)
        
        # MOCK LOGIC: Calculate derived costs from components
        component_costs = 0.0
        for comp in state.components.values():
             component_costs += (comp.capacity.cost_per_hour_usd * 24.0)
             
        return base_cost + component_costs

    def generate_cost_forecast(self, state: PlatformStateSnapshot) -> Forecast:
        """Generates a multi-day cost forecast."""
        daily = self.estimate_daily_cost(state)
        # Linear projection with minor jitter
        predicted = [daily, daily * 1.02, daily * 1.05, daily * 1.06, daily * 1.08]
        
        return Forecast(
            metric_name="daily_cost_usd",
            predicted_values=predicted,
            time_horizon_hours=120, # 5 days
            confidence_score=0.85
        )
