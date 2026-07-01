import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class UAMSEventType(str, Enum):
    MEMORY_CREATED = "MEMORY_CREATED"
    MEMORY_RETRIEVED = "MEMORY_RETRIEVED"
    MEMORY_UPDATED = "MEMORY_UPDATED"
    MEMORY_CONSOLIDATED = "MEMORY_CONSOLIDATED"
    MEMORY_ARCHIVED = "MEMORY_ARCHIVED"
    MEMORY_DELETED = "MEMORY_DELETED"
    MEMORY_ACCESS_DENIED = "MEMORY_ACCESS_DENIED"
    INDEX_FAILED = "INDEX_FAILED"
    CONSOLIDATION_FAILED = "CONSOLIDATION_FAILED"

class UAMSEvent(BaseModel):
    event_type: UAMSEventType
    memory_id: Optional[str] = None
    memory_type: Optional[str] = None
    owner_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class UAMSEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: UAMSEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: UAMSEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

uams_events = UAMSEventBus()
