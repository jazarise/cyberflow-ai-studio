import time
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class TwinEventType(str, Enum):
    TWIN_SYNC_COMPLETED = "TWIN_SYNC_COMPLETED"
    SYNC_FAILED = "SYNC_FAILED"
    SCENARIO_CREATED = "SCENARIO_CREATED"
    SIMULATION_STARTED = "SIMULATION_STARTED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    SIMULATION_ABORTED = "SIMULATION_ABORTED"
    FORECAST_GENERATED = "FORECAST_GENERATED"
    FORECAST_FAILED = "FORECAST_FAILED"
    MODEL_VALIDATION_FAILED = "MODEL_VALIDATION_FAILED"

class TwinEvent(BaseModel):
    event_type: TwinEventType
    tenant_id: Optional[str] = None
    simulation_id: Optional[str] = None
    scenario_id: Optional[str] = None
    correlation_id: str = Field(default_factory=lambda: str(import_uuid().uuid4()))
    timestamp: float = Field(default_factory=time.time)
    prediction_confidence: Optional[float] = None
    duration_sec: Optional[float] = None
    payload: Dict[str, Any] = Field(default_factory=dict)

def import_uuid():
    import uuid
    return uuid

class TwinEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: TwinEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: TwinEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

twin_events = TwinEventBus()
