import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class ALOEEventType(str, Enum):
    LEARNING_CYCLE_STARTED = "LEARNING_CYCLE_STARTED"
    OPPORTUNITY_DETECTED = "OPPORTUNITY_DETECTED"
    OPTIMIZATION_PROPOSED = "OPTIMIZATION_PROPOSED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    EXPERIMENT_STARTED = "EXPERIMENT_STARTED"
    EXPERIMENT_COMPLETED = "EXPERIMENT_COMPLETED"
    OPTIMIZATION_DEPLOYED = "OPTIMIZATION_DEPLOYED"
    ROLLBACK_COMPLETED = "ROLLBACK_COMPLETED"
    OPTIMIZATION_REJECTED = "OPTIMIZATION_REJECTED"

class ALOEEvent(BaseModel):
    event_type: ALOEEventType
    optimization_id: Optional[str] = None
    experiment_id: Optional[str] = None
    tenant_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class ALOEEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: ALOEEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: ALOEEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

aloe_events = ALOEEventBus()
