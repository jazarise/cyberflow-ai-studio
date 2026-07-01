import logging
from src.ai_hub.events import hub_events, HubEvent, HubEventType
from src.ai_hub.models import AIRequest

logger = logging.getLogger(__name__)

class TelemetryTracker:
    def __init__(self):
        hub_events.subscribe(HubEventType.REQUEST_EXECUTED, self._on_request_executed)
        hub_events.subscribe(HubEventType.FALLBACK_TRIGGERED, self._on_fallback)
        self.metrics = {
            "total_requests": 0,
            "total_cost": 0.0,
            "fallbacks": 0
        }

    def _on_request_executed(self, event: HubEvent):
        self.metrics["total_requests"] += 1
        if event.estimated_cost:
            self.metrics["total_cost"] += event.estimated_cost
            
    def _on_fallback(self, event: HubEvent):
        self.metrics["fallbacks"] += 1
