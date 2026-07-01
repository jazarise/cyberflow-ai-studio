import time
import uuid
from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class EDPEventType(str, Enum):
    DATASET_INGESTED = "DATASET_INGESTED"
    CATALOG_UPDATED = "CATALOG_UPDATED"
    QUALITY_VALIDATED = "QUALITY_VALIDATED"
    LINEAGE_UPDATED = "LINEAGE_UPDATED"
    DATASET_VERSION_CREATED = "DATASET_VERSION_CREATED"
    INGESTION_FAILED = "INGESTION_FAILED"
    QUALITY_CHECK_FAILED = "QUALITY_CHECK_FAILED"
    SCHEMA_CONFLICT = "SCHEMA_CONFLICT"
    RETENTION_VIOLATION = "RETENTION_VIOLATION"
    ACCESS_DENIED = "ACCESS_DENIED"

class EDPEvent(BaseModel):
    event_type: EDPEventType
    dataset_id: Optional[str] = None
    version: Optional[int] = None
    tenant_id: Optional[str] = None
    quality_score: Optional[float] = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class EDPEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: EDPEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: EDPEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

edp_events = EDPEventBus()
