import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class AOCEventType(str, Enum):
    HEALTH_UPDATED = "HEALTH_UPDATED"
    ANOMALY_DETECTED = "ANOMALY_DETECTED"
    INCIDENT_CREATED = "INCIDENT_CREATED"
    PLAYBOOK_SELECTED = "PLAYBOOK_SELECTED"
    ACTION_EXECUTED = "ACTION_EXECUTED"
    INCIDENT_RESOLVED = "INCIDENT_RESOLVED"
    PLAYBOOK_FAILED = "PLAYBOOK_FAILED"
    ESCALATION_REQUIRED = "ESCALATION_REQUIRED"
    AUTOMATION_ABORTED = "AUTOMATION_ABORTED"
    SLA_BREACHED = "SLA_BREACHED"
    SERVICE_DEGRADED = "SERVICE_DEGRADED"

class AOCEvent(BaseModel):
    event_type: AOCEventType
    incident_id: Optional[str] = None
    service_id: Optional[str] = None
    tenant_id: Optional[str] = None
    severity: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class AOCEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AOCEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AOCEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

aoc_events = AOCEventBus()
