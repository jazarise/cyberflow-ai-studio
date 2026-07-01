from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class TenantEventType(str, Enum):
    TENANT_CREATED = "TENANT_CREATED"
    TENANT_PROVISIONED = "TENANT_PROVISIONED"
    QUOTA_EXCEEDED = "QUOTA_EXCEEDED"
    TENANT_SUSPENDED = "TENANT_SUSPENDED"
    TENANT_DELETED = "TENANT_DELETED"
    ISOLATION_VIOLATION = "ISOLATION_VIOLATION"

class TenantEvent(BaseModel):
    event_type: TenantEventType
    tenant_id: str
    payload: Dict[str, Any] = {}

class TenantEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: TenantEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: TenantEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

tenant_events = TenantEventBus()
