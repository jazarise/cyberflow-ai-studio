from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class GraphEventType(str, Enum):
    ENTITY_CREATED = "ENTITY_CREATED"
    RELATIONSHIP_CREATED = "RELATIONSHIP_CREATED"
    GRAPH_UPDATED = "GRAPH_UPDATED"
    INGESTION_FAILED = "INGESTION_FAILED"

class GraphEvent(BaseModel):
    event_type: GraphEventType
    tenant_id: str
    entity_id: Optional[str] = None
    relationship_id: Optional[str] = None
    payload: Dict[str, Any] = {}

class GraphEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: GraphEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: GraphEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

graph_events = GraphEventBus()
