import uuid
from datetime import datetime
from typing import List
from .models import Alert, AlertSeverity
from .logging import setup_logger

logger = setup_logger(__name__)

class AlertManager:
    def __init__(self, event_bus=None):
        self.event_bus = event_bus
        self.active_alerts: List[Alert] = []
        
    def fire(self, component: str, severity: AlertSeverity, message: str):
        alert = Alert(
            id=str(uuid.uuid4()),
            component=component,
            severity=severity,
            message=message,
            timestamp=datetime.now().isoformat()
        )
        self.active_alerts.append(alert)
        logger.error(f"ALERT [{severity.value.upper()}]: {component} - {message}")
        
        if self.event_bus:
            # Route to Telegram/Dashboard
            pass
