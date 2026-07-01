from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class APIEventType(str, Enum):
    API_REQUEST_RECEIVED = "API_REQUEST_RECEIVED"
    API_RESPONSE_SENT = "API_RESPONSE_SENT"
    WEBHOOK_FAILED = "WEBHOOK_FAILED"
    WEBHOOK_DELIVERED = "WEBHOOK_DELIVERED"
    AUTH_FAILED = "AUTH_FAILED"

class APIEvent(BaseModel):
    event_type: APIEventType
    payload: Dict[str, Any] = {}
    tenant_id: Optional[str] = None
    request_id: Optional[str] = None

class APIEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: APIEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: APIEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

api_events = APIEventBus()
