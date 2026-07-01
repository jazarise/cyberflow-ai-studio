import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class AgentEventType(str, Enum):
    AGENT_REGISTERED = "AGENT_REGISTERED"
    AGENT_READY = "AGENT_READY"
    TASK_ASSIGNED = "TASK_ASSIGNED"
    TASK_COMPLETED = "TASK_COMPLETED"
    HEARTBEAT_TIMEOUT = "HEARTBEAT_TIMEOUT"
    SANDBOX_VIOLATION = "SANDBOX_VIOLATION"
    AGENT_FAILED = "AGENT_FAILED"

class AgentEvent(BaseModel):
    event_type: AgentEventType
    agent_id: Optional[str] = None
    task_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class AgentEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AgentEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AgentEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

agent_events = AgentEventBus()
