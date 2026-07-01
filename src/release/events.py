from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any

class ReleaseEventType(str, Enum):
    VALIDATION_COMPLETED = "VALIDATION_COMPLETED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    BENCHMARK_COMPLETED = "BENCHMARK_COMPLETED"
    GENERAL_AVAILABILITY_RELEASED = "GENERAL_AVAILABILITY_RELEASED"

class ReleaseEvent(BaseModel):
    event_type: ReleaseEventType
    payload: Dict[str, Any] = {}

class ReleaseEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: ReleaseEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: ReleaseEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

release_events = ReleaseEventBus()
