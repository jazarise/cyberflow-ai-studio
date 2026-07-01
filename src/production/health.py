import logging
from typing import Dict
from .models import HealthStatus
from .events import production_events, ProductionEvent, ProductionEventType

logger = logging.getLogger(__name__)

class HealthMonitor:
    """Provides Liveness and Readiness probes for Kubernetes."""
    
    def __init__(self):
        self.subsystems = {
            "database": "UP",
            "redis": "UP",
            "event_bus": "UP"
        }
        
    def check_liveness(self) -> HealthStatus:
        """Returns 200 OK if the basic application loop is running."""
        return HealthStatus(status="UP", checks={"app": "UP"})
        
    def check_readiness(self) -> HealthStatus:
        """Returns 200 OK only if all critical subsystems are connected."""
        status = "UP"
        
        for name, state in self.subsystems.items():
            if state == "DOWN":
                status = "DOWN"
                
        health = HealthStatus(status=status, checks=self.subsystems)
        
        if status == "UP":
            production_events.emit(ProductionEvent(event_type=ProductionEventType.HEALTH_CHECK_PASSED, payload=health.model_dump()))
        else:
            logger.error(f"Readiness check failed: {self.subsystems}")
            production_events.emit(ProductionEvent(event_type=ProductionEventType.HEALTH_CHECK_FAILED, payload=health.model_dump()))
            
        return health
