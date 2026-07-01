from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class AnalyticsEventType(str, Enum):
    METRIC_COLLECTED = "METRIC_COLLECTED"
    KPI_UPDATED = "KPI_UPDATED"
    FORECAST_GENERATED = "FORECAST_GENERATED"
    ANOMALY_DETECTED = "ANOMALY_DETECTED"
    RECOMMENDATION_CREATED = "RECOMMENDATION_CREATED"

class AnalyticsEvent(BaseModel):
    event_type: AnalyticsEventType
    tenant_id: str
    payload: Dict[str, Any] = {}

class AnalyticsEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AnalyticsEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AnalyticsEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

analytics_events = AnalyticsEventBus()
