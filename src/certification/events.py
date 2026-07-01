import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class PCECEventType(str, Enum):
    PLATFORM_VALIDATION_STARTED = "PLATFORM_VALIDATION_STARTED"
    INTEROPERABILITY_VALIDATED = "INTEROPERABILITY_VALIDATED"
    WORKFLOW_CERTIFIED = "WORKFLOW_CERTIFIED"
    SDK_GENERATED = "SDK_GENERATED"
    DOCUMENTATION_PUBLISHED = "DOCUMENTATION_PUBLISHED"
    MIGRATION_VALIDATED = "MIGRATION_VALIDATED"
    RELEASE_CANDIDATE_CREATED = "RELEASE_CANDIDATE_CREATED"
    ENTERPRISE_CERTIFIED = "ENTERPRISE_CERTIFIED"
    VERSION_1_RELEASED = "VERSION_1_RELEASED"
    CERTIFICATION_FAILED = "CERTIFICATION_FAILED"

class PCECEvent(BaseModel):
    event_type: PCECEventType
    version: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class PCECEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: PCECEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: PCECEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

pcec_events = PCECEventBus()
