from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any

class RenderEventType(str, Enum):
    RENDER_QUEUED = "RENDER_QUEUED"
    WORKER_ASSIGNED = "WORKER_ASSIGNED"
    RENDER_STARTED = "RENDER_STARTED"
    RENDER_VALIDATED = "RENDER_VALIDATED"
    RENDER_COMPLETED = "RENDER_COMPLETED"
    WORKER_OFFLINE = "WORKER_OFFLINE"
    RENDER_FAILED = "RENDER_FAILED"

class RenderEvent(BaseModel):
    event_type: RenderEventType
    job_id: str
    payload: Dict[str, Any] = {}

class RenderEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: RenderEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: RenderEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

render_events = RenderEventBus()
