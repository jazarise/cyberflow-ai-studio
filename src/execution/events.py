import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class LAEEEventType(str, Enum):
    EXECUTION_CREATED = "EXECUTION_CREATED"
    EXECUTION_STARTED = "EXECUTION_STARTED"
    CHECKPOINT_CREATED = "CHECKPOINT_CREATED"
    EXECUTION_PAUSED = "EXECUTION_PAUSED"
    APPROVAL_REQUESTED = "APPROVAL_REQUESTED"
    APPROVAL_GRANTED = "APPROVAL_GRANTED"
    EXECUTION_RESUMED = "EXECUTION_RESUMED"
    EXECUTION_COMPLETED = "EXECUTION_COMPLETED"
    CHECKPOINT_FAILED = "CHECKPOINT_FAILED"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    RECOVERY_STARTED = "RECOVERY_STARTED"
    RECOVERY_COMPLETED = "RECOVERY_COMPLETED"
    ROLLBACK_STARTED = "ROLLBACK_STARTED"
    EXECUTION_ABORTED = "EXECUTION_ABORTED"

class LAEEEvent(BaseModel):
    event_type: LAEEEventType
    execution_id: Optional[str] = None
    plan_id: Optional[str] = None
    tenant_id: Optional[str] = None
    checkpoint_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class LAEEEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: LAEEEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: LAEEEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

laee_events = LAEEEventBus()
