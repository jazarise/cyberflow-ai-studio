import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class APEEventType(str, Enum):
    GOAL_RECEIVED = "GOAL_RECEIVED"
    PLAN_CREATED = "PLAN_CREATED"
    TASK_DECOMPOSED = "TASK_DECOMPOSED"
    DEPENDENCY_GRAPH_BUILT = "DEPENDENCY_GRAPH_BUILT"
    PLAN_OPTIMIZED = "PLAN_OPTIMIZED"
    PLAN_APPROVED = "PLAN_APPROVED"
    EXECUTION_STARTED = "EXECUTION_STARTED"
    PLAN_REPLANNED = "PLAN_REPLANNED"
    PLAN_FAILED = "PLAN_FAILED"
    DEPENDENCY_CYCLE_DETECTED = "DEPENDENCY_CYCLE_DETECTED"

class APEEvent(BaseModel):
    event_type: APEEventType
    plan_id: Optional[str] = None
    goal_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class APEEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: APEEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: APEEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

ape_events = APEEventBus()
