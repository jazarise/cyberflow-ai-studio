import logging
from .models import Event, EventType
from .events import event_bus

logger = logging.getLogger(__name__)

class Scheduler:
    def trigger_daily_run(self):
        """Simulates a cron-based daily trigger."""
        logger.info("Scheduler triggered daily run.")
        event_bus.emit(Event(event_type=EventType.MANUAL_GENERATE_REQUESTED, payload={"source": "scheduler"}))
