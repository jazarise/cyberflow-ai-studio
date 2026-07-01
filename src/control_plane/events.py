import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class EACPEventType(str, Enum):
    RESOURCE_REGISTERED = "RESOURCE_REGISTERED"
    HEALTH_UPDATED = "HEALTH_UPDATED"
    TELEMETRY_RECEIVED = "TELEMETRY_RECEIVED"
    ALERT_CREATED = "ALERT_CREATED"
    AUTONOMOUS_ACTION_STARTED = "AUTONOMOUS_ACTION_STARTED"
    AUTONOMOUS_ACTION_COMPLETED = "AUTONOMOUS_ACTION_COMPLETED"
    SECURITY_POLICY_BLOCKED = "SECURITY_POLICY_BLOCKED"

class EACPEvent(BaseModel):
    event_type: EACPEventType
    resource_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class EACPEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: EACPEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: EACPEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

eacp_events = EACPEventBus()
