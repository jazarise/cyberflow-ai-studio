import logging
from typing import Callable, Dict, List
from .models import Event, EventType

logger = logging.getLogger(__name__)

import traceback

class EventBus:
    def __init__(self):
        self._subscribers: Dict[EventType, List[Callable[[Event], None]]] = {}
        self.dlq: List[Dict] = []

    def subscribe(self, event_type: EventType, callback: Callable[[Event], None]):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def emit(self, event: Event):
        import time
        handlers = self._subscribers.get(event.event_type, [])
        if not handlers:
            logger.warning(f"EventBus: No handlers found for event {event.event_type.value} (Job: {event.job_id})")
            return
            
        logger.info(f"EventBus routing {event.event_type.value} for Job {event.job_id} to {len(handlers)} handlers")
        
        for handler in handlers:
            start_time = time.time()
            try:
                handler(event)
                elapsed = time.time() - start_time
                logger.info(f"EventBus metric: Handler {handler.__name__} processed {event.event_type.value} in {elapsed:.3f}s")
            except Exception as e:
                elapsed = time.time() - start_time
                logger.error(f"EventBus metric: Handler {handler.__name__} FAILED {event.event_type.value} after {elapsed:.3f}s")
                logger.error(f"Error details: {e}")
                logger.error(traceback.format_exc())
                self.dlq.append({
                    "event": event,
                    "handler": handler.__name__,
                    "error": str(e)
                })

# Global singleton
event_bus = EventBus()
