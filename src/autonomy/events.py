import time
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class AutonomyEventType(str, Enum):
    SITUATION_DETECTED = "SITUATION_DETECTED"
    GOAL_SELECTED = "GOAL_SELECTED"
    PLAN_GENERATED = "PLAN_GENERATED"
    POLICY_APPROVED = "POLICY_APPROVED"
    POLICY_DENIED = "POLICY_DENIED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    SIMULATION_FAILED = "SIMULATION_FAILED"
    DECISION_EXECUTED = "DECISION_EXECUTED"
    EXECUTION_FAILED = "EXECUTION_FAILED"
    ROLLBACK_COMPLETED = "ROLLBACK_COMPLETED"
    DECISION_ABORTED = "DECISION_ABORTED"
    OUTCOME_EVALUATED = "OUTCOME_EVALUATED"
    APPROVAL_REQUESTED = "APPROVAL_REQUESTED"
    APPROVAL_RESOLVED = "APPROVAL_RESOLVED"

class AutonomyEvent(BaseModel):
    event_type: AutonomyEventType
    tenant_id: Optional[str] = None
    decision_id: Optional[str] = None
    goal_id: Optional[str] = None
    action: Optional[str] = None
    confidence: Optional[float] = None
    risk_score: Optional[str] = None
    policy_reference: Optional[str] = None
    correlation_id: Optional[str] = None
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class AutonomyEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AutonomyEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AutonomyEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

# Global local event bus instance
autonomy_events = AutonomyEventBus()
