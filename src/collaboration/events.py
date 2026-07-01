import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class ACFEventType(str, Enum):
    TEAM_CREATED = "TEAM_CREATED"
    GOAL_DECOMPOSING = "GOAL_DECOMPOSING"
    GOAL_DECOMPOSED = "GOAL_DECOMPOSED"
    TASK_DELEGATED = "TASK_DELEGATED"
    COLLABORATION_STARTED = "COLLABORATION_STARTED"
    CONSENSUS_REACHED = "CONSENSUS_REACHED"
    GOAL_COMPLETED = "GOAL_COMPLETED"
    TEAM_FORMATION_FAILED = "TEAM_FORMATION_FAILED"
    CONSENSUS_FAILED = "CONSENSUS_FAILED"

class ACFEvent(BaseModel):
    event_type: ACFEventType
    goal_id: Optional[str] = None
    team_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class ACFEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: ACFEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: ACFEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

acf_events = ACFEventBus()
