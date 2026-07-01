import logging
from typing import Dict, Any
from .warehouse import TimeSeriesWarehouse
from .collector import TelemetryCollector
from .kpi import KPIEngine
from .forecasting import PredictionEngine
from .anomaly import AnomalyDetector
from .recommendations import RecommendationEngine
from .dashboards import DashboardGenerator

logger = logging.getLogger(__name__)

class AnalyticsManager:
    """Facade orchestrating the BI and Analytics pipeline."""
    
    def __init__(self):
        self.warehouse = TimeSeriesWarehouse()
        self.collector = TelemetryCollector(self.warehouse)
        self.kpis = KPIEngine(self.warehouse)
        self.forecasting = PredictionEngine(self.warehouse)
        self.anomaly = AnomalyDetector(self.warehouse)
        self.recommendations = RecommendationEngine()
        self.dashboards = DashboardGenerator()
        
    def get_dashboard(self, tenant_id: str, role: str = "executive") -> Dict[str, Any]:
        """Runs the pipeline on-the-fly for dashboard rendering (mock flow)."""
        logger.info(f"Fetching {role} dashboard for {tenant_id}")
        
        kpi = self.kpis.calculate_kpi(tenant_id, "Avg Token Usage", "llm_tokens", target=1000)
        forecast = self.forecasting.forecast(tenant_id, "llm_tokens")
        
        # Check for anomalies to drive recommendations
        context = {"kpis": [kpi], "forecasts": [forecast]}
        
        if self.anomaly.check_for_anomalies(tenant_id, "llm_tokens", 5000):
            context["queue_anomaly"] = True
            
        recs = self.recommendations.generate(tenant_id, context)
        context["recommendations"] = recs
        
        if role == "executive":
            return self.dashboards.generate_executive_dashboard(tenant_id, context)
            
        return {}
