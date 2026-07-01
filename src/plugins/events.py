import logging
from typing import Dict, List, Optional, Callable
from .models import Capability, EventType
from .interfaces import BasePlugin

logger = logging.getLogger(__name__)

class EventBus:
    def __init__(self):
        self._subscribers: Dict[EventType, List[Callable]] = {
            evt: [] for evt in EventType
        }
        
    def subscribe(self, event_type: EventType, callback: Callable):
        if callback not in self._subscribers[event_type]:
            self._subscribers[event_type].append(callback)
            
    def publish(self, event_type: EventType, payload: Dict[str, Any]):
        logger.debug(f"Publishing event {event_type.value}")
        for callback in self._subscribers[event_type]:
            try:
                callback(payload)
            except Exception as e:
                logger.error(f"Event subscriber failed on {event_type.value}: {e}")

global_event_bus = EventBus()
