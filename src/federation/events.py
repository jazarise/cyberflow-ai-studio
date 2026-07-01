import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class FKNEventType(str, Enum):
    SOURCE_REGISTERED = "SOURCE_REGISTERED"
    SYNC_COMPLETED = "SYNC_COMPLETED"
    FEDERATED_QUERY_EXECUTED = "FEDERATED_QUERY_EXECUTED"
    LINK_CREATED = "LINK_CREATED"
    KNOWLEDGE_UPDATED = "KNOWLEDGE_UPDATED"
    SOURCE_UNAVAILABLE = "SOURCE_UNAVAILABLE"
    SYNC_FAILED = "SYNC_FAILED"
    LINK_CONFLICT = "LINK_CONFLICT"
    QUERY_TIMEOUT = "QUERY_TIMEOUT"
    PROVENANCE_ERROR = "PROVENANCE_ERROR"
    ACCESS_DENIED = "ACCESS_DENIED"

class FKNEvent(BaseModel):
    event_type: FKNEventType
    source_id: Optional[str] = None
    tenant_id: Optional[str] = None
    query_id: Optional[str] = None
    confidence: Optional[float] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class FKNEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: FKNEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: FKNEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

fkn_events = FKNEventBus()
