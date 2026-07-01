from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any

class AdminEventType(str, Enum):
    SYSTEM_HEALTH_UPDATED = "SYSTEM_HEALTH_UPDATED"
    ALERT_CREATED = "ALERT_CREATED"
    ALERT_RESOLVED = "ALERT_RESOLVED"
    AUDIT_LOGGED = "AUDIT_LOGGED"
    BACKUP_COMPLETED = "BACKUP_COMPLETED"
    BACKUP_FAILED = "BACKUP_FAILED"

class AdminEvent(BaseModel):
    event_type: AdminEventType
    payload: Dict[str, Any] = {}

class AdminEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AdminEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AdminEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

admin_events = AdminEventBus()
