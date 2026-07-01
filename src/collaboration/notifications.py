import logging

logger = logging.getLogger(__name__)

class NotificationManager:
    def __init__(self, event_bus=None):
        self.event_bus = event_bus # Mocking connection to EventBus
        
    def notify(self, event_type: str, payload: dict):
        logger.info(f"Notification Sent: {event_type} | {payload}")
        if self.event_bus:
            # self.event_bus.publish(event_type, payload)
            pass
