import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class PlatformEventType(str, Enum):
    PLATFORM_STARTING = "PLATFORM_STARTING"
    PLATFORM_READY = "PLATFORM_READY"
    STARTUP_FAILED = "STARTUP_FAILED"
    UPGRADE_STARTED = "UPGRADE_STARTED"
    UPGRADE_COMPLETED = "UPGRADE_COMPLETED"
    DIAGNOSTICS_COMPLETED = "DIAGNOSTICS_COMPLETED"
    API_REQUEST_ROUTED = "API_REQUEST_ROUTED"
    AUTH_FAILED = "AUTH_FAILED"

class PlatformEvent(BaseModel):
    event_type: PlatformEventType
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class PlatformEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: PlatformEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: PlatformEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

platform_events = PlatformEventBus()
