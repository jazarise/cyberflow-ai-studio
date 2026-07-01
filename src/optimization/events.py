import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class AOEEventType(str, Enum):
    OPTIMIZATION_DETECTED = "OPTIMIZATION_DETECTED"
    PLAN_GENERATED = "PLAN_GENERATED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    SIMULATION_FAILED = "SIMULATION_FAILED"
    POLICY_APPROVED = "POLICY_APPROVED"
    OPTIMIZATION_REJECTED = "OPTIMIZATION_REJECTED"
    OPTIMIZATION_EXECUTED = "OPTIMIZATION_EXECUTED"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    ROLLBACK_COMPLETED = "ROLLBACK_COMPLETED"
    OUTCOME_MEASURED = "OUTCOME_MEASURED"
    OPTIMIZATION_ABORTED = "OPTIMIZATION_ABORTED"

class AOEEvent(BaseModel):
    event_type: AOEEventType
    optimization_id: Optional[str] = None
    tenant_id: Optional[str] = None
    target_component: Optional[str] = None
    estimated_impact: Optional[str] = None
    actual_impact: Optional[str] = None
    confidence: Optional[float] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class AOEEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AOEEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AOEEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

aoe_events = AOEEventBus()
