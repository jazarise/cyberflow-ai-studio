from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class BuilderEventType(str, Enum):
    WORKFLOW_CREATED = "WORKFLOW_CREATED"
    WORKFLOW_VALIDATED = "WORKFLOW_VALIDATED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    COMPILATION_FAILED = "COMPILATION_FAILED"

class BuilderEvent(BaseModel):
    event_type: BuilderEventType
    graph_id: str
    payload: Dict[str, Any] = {}

class BuilderEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: BuilderEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: BuilderEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

builder_events = BuilderEventBus()
