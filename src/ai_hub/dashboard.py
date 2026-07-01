import logging
from typing import Dict, Any
from src.ai_hub.telemetry import TelemetryTracker
from src.ai_hub.registry import ModelRegistry

logger = logging.getLogger(__name__)

class HubDashboard:
    """Formats AI Hub telemetry and registry data for the UI."""
    
    def __init__(self, registry: ModelRegistry, telemetry: TelemetryTracker):
        self.registry = registry
        self.telemetry = telemetry

    def get_dashboard_data(self) -> Dict[str, Any]:
        return {
            "registered_providers": len(self.registry.providers),
            "registered_models": len(self.registry.models),
            "total_requests": self.telemetry.metrics["total_requests"],
            "total_cost_usd": self.telemetry.metrics["total_cost"],
            "fallback_events": self.telemetry.metrics["fallbacks"]
        }
