import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class EPRPHEventType(str, Enum):
    VALIDATION_STARTED = "VALIDATION_STARTED"
    TESTS_COMPLETED = "TESTS_COMPLETED"
    CHAOS_COMPLETED = "CHAOS_COMPLETED"
    SECURITY_CERTIFIED = "SECURITY_CERTIFIED"
    SECURITY_GATE_FAILED = "SECURITY_GATE_FAILED"
    RELEASE_CERTIFIED = "RELEASE_CERTIFIED"
    DEPLOYMENT_APPROVED = "DEPLOYMENT_APPROVED"

class EPRPHEvent(BaseModel):
    event_type: EPRPHEventType
    release_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class EPRPHEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: EPRPHEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: EPRPHEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

eprph_events = EPRPHEventBus()
