import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class ADIEEventType(str, Enum):
    DECISION_REQUESTED = "DECISION_REQUESTED"
    CONTEXT_COLLECTED = "CONTEXT_COLLECTED"
    ALTERNATIVES_GENERATED = "ALTERNATIVES_GENERATED"
    RISK_ANALYZED = "RISK_ANALYZED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    DECISION_SELECTED = "DECISION_SELECTED"
    DECISION_APPROVED = "DECISION_APPROVED"
    EXECUTION_DELEGATED = "EXECUTION_DELEGATED"
    DECISION_REJECTED = "DECISION_REJECTED"
    POLICY_BLOCKED = "POLICY_BLOCKED"

class ADIEEvent(BaseModel):
    event_type: ADIEEventType
    decision_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class ADIEEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: ADIEEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: ADIEEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

adie_events = ADIEEventBus()
