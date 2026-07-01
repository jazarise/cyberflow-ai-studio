import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class EAMEventType(str, Enum):
    PACKAGE_CREATED = "PACKAGE_CREATED"
    PACKAGE_VALIDATED = "PACKAGE_VALIDATED"
    PACKAGE_APPROVED = "PACKAGE_APPROVED"
    PACKAGE_PUBLISHED = "PACKAGE_PUBLISHED"
    PACKAGE_INSTALLED = "PACKAGE_INSTALLED"
    PACKAGE_UPDATED = "PACKAGE_UPDATED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    DEPENDENCY_CONFLICT = "DEPENDENCY_CONFLICT"
    INSTALLATION_FAILED = "INSTALLATION_FAILED"
    SECURITY_SCAN_FAILED = "SECURITY_SCAN_FAILED"
    ROLLBACK_COMPLETED = "ROLLBACK_COMPLETED"

class EAMEvent(BaseModel):
    event_type: EAMEventType
    package_id: Optional[str] = None
    tenant_id: Optional[str] = None
    publisher: Optional[str] = None
    version: Optional[str] = None
    action: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class EAMEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: EAMEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: EAMEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

eam_events = EAMEventBus()
