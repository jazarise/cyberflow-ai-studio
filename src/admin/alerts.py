import uuid
import logging
from typing import List, Dict
from .models import Alert, AlertSeverity, SubsystemHealth, HealthState, SystemMetrics
from .events import admin_events, AdminEvent, AdminEventType

logger = logging.getLogger(__name__)

class AlertEngine:
    def __init__(self):
        self.active_alerts: Dict[str, Alert] = {}

    def evaluate_health(self, health_checks: List[SubsystemHealth]):
        for check in health_checks:
            if check.state == HealthState.OFFLINE:
                self._create_alert(
                    severity=AlertSeverity.CRITICAL,
                    source=check.name,
                    message=f"{check.name} is OFFLINE: {check.message}"
                )
            elif check.state == HealthState.DEGRADED:
                self._create_alert(
                    severity=AlertSeverity.WARNING,
                    source=check.name,
                    message=f"{check.name} is DEGRADED: {check.message}"
                )

    def evaluate_metrics(self, metrics: SystemMetrics):
        if metrics.cpu_percent > 90.0:
            self._create_alert(
                severity=AlertSeverity.WARNING,
                source="Infrastructure",
                message=f"High CPU utilization: {metrics.cpu_percent}%"
            )
            
        if metrics.failed_jobs > 10:
            self._create_alert(
                severity=AlertSeverity.CRITICAL,
                source="Queue",
                message=f"High render failure rate: {metrics.failed_jobs} failed jobs"
            )

    def _create_alert(self, severity: AlertSeverity, source: str, message: str):
        # Deduplicate identical active alerts for the same source
        for active in self.active_alerts.values():
            if active.source == source and active.message == message and not active.resolved:
                return # Already alerting for this
                
        alert = Alert(
            alert_id=str(uuid.uuid4()),
            severity=severity,
            source=source,
            message=message
        )
        self.active_alerts[alert.alert_id] = alert
        
        admin_events.emit(AdminEvent(
            event_type=AdminEventType.ALERT_CREATED,
            payload=alert.model_dump()
        ))
        
        logger.warning(f"ALERT [{alert.severity}]: {alert.source} - {alert.message}")

    def resolve_alert(self, alert_id: str):
        if alert_id in self.active_alerts:
            self.active_alerts[alert_id].resolved = True
            admin_events.emit(AdminEvent(
                event_type=AdminEventType.ALERT_RESOLVED,
                payload={"alert_id": alert_id}
            ))

    def get_active_alerts(self) -> List[Alert]:
        return [a for a in self.active_alerts.values() if not a.resolved]
