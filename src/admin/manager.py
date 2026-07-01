import logging
from typing import Dict, Any

from .health import HealthMonitor
from .metrics import MetricsCollector
from .audit import AuditLogger
from .costs import CostTracker
from .alerts import AlertEngine
from .backups import BackupManager

logger = logging.getLogger(__name__)

class AdminManager:
    """Facade for the Enterprise Operations Center."""
    def __init__(self):
        self.health = HealthMonitor()
        self.metrics = MetricsCollector()
        self.audit = AuditLogger()
        self.costs = CostTracker()
        self.alerts = AlertEngine()
        self.backups = BackupManager()

    def generate_dashboard_payload(self) -> Dict[str, Any]:
        """Aggregates all operations data into a single payload for the frontend UI."""
        logger.info("Generating full admin dashboard payload...")
        
        # 1. Fetch Health (and trigger alerts if OFFLINE/DEGRADED)
        system_health = self.health.check_all()
        self.alerts.evaluate_health(system_health)
        
        # 2. Fetch Metrics (and trigger capacity alerts)
        live_metrics = self.metrics.collect()
        self.alerts.evaluate_metrics(live_metrics)
        
        # 3. Assemble JSON Payload
        payload = {
            "health": [h.model_dump() for h in system_health],
            "metrics": live_metrics.model_dump(),
            "costs": [c.model_dump() for c in self.costs.get_cost_estimates()],
            "active_alerts": [a.model_dump() for a in self.alerts.get_active_alerts()],
            "recent_audits": [a.model_dump() for a in self.audit.get_recent_logs(10)],
            "backups": self.backups.get_status()
        }
        
        return payload
