from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any

class AssetEventType(str, Enum):
    ASSET_UPLOADED = "ASSET_UPLOADED"
    ASSET_VALIDATED = "ASSET_VALIDATED"
    ASSET_TAGGED = "ASSET_TAGGED"
    ASSET_READY = "ASSET_READY"
    ASSET_USED = "ASSET_USED"
    ASSET_VALIDATION_FAILED = "ASSET_VALIDATION_FAILED"
    ASSET_IMPORT_FAILED = "ASSET_IMPORT_FAILED"

class AssetEvent(BaseModel):
    event_type: AssetEventType
    asset_id: str
    payload: Dict[str, Any] = {}

class AssetEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: AssetEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: AssetEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

asset_events = AssetEventBus()
