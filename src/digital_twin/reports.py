import logging
from typing import List
from .models import SimulationResult, Forecast

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generates structured simulation reports."""
    
    def __init__(self):
        pass
        
    def generate_simulation_report(self, result: SimulationResult) -> str:
        report = f"Simulation Report: {result.simulation_id}\n"
        report += f"Scenario ID: {result.scenario_id}\n"
        report += f"Success Probability: {result.success_probability*100:.1f}%\n"
        report += f"Cost Delta: ${result.cost_delta_usd:.2f}\n"
        report += f"Side Effects: {', '.join(result.side_effects) if result.side_effects else 'None'}\n"
        return report

    def generate_forecast_report(self, forecast: Forecast) -> str:
        report = f"Forecast Report: {forecast.forecast_id}\n"
        report += f"Metric: {forecast.metric_name}\n"
        report += f"Predicted Values: {forecast.predicted_values}\n"
        report += f"Recommendation: {forecast.recommendation}\n"
        return report
