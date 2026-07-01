from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class SecurityEventType(str, Enum):
    USER_LOGIN = "USER_LOGIN"
    LOGIN_FAILED = "LOGIN_FAILED"
    MFA_VERIFIED = "MFA_VERIFIED"
    TOKEN_ISSUED = "TOKEN_ISSUED"
    ACCESS_GRANTED = "ACCESS_GRANTED"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    SECRET_ROTATED = "SECRET_ROTATED"
    SECURITY_ALERT = "SECURITY_ALERT"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"

class SecurityEvent(BaseModel):
    event_type: SecurityEventType
    user_id: Optional[str] = None
    payload: Dict[str, Any] = {}

class SecurityEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: SecurityEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: SecurityEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

security_events = SecurityEventBus()
