import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class HubEventType(str, Enum):
    MODEL_REQUEST_RECEIVED = "MODEL_REQUEST_RECEIVED"
    MODEL_SELECTED = "MODEL_SELECTED"
    REQUEST_EXECUTED = "REQUEST_EXECUTED"
    RESPONSE_EVALUATED = "RESPONSE_EVALUATED"
    USAGE_RECORDED = "USAGE_RECORDED"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    ROUTING_FAILED = "ROUTING_FAILED"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    FALLBACK_TRIGGERED = "FALLBACK_TRIGGERED"
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"

class HubEvent(BaseModel):
    event_type: HubEventType
    request_id: Optional[str] = None
    tenant_id: Optional[str] = None
    model: Optional[str] = None
    provider: Optional[str] = None
    latency: Optional[float] = None
    token_usage: Optional[int] = None
    estimated_cost: Optional[float] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class HubEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: HubEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: HubEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

hub_events = HubEventBus()
