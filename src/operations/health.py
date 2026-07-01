from typing import Dict, Callable
from .models import HealthStatus
from .logging import setup_logger

logger = setup_logger(__name__)

class HealthMonitor:
    def __init__(self):
        self.checks: Dict[str, Callable[[], bool]] = {}
        
    def register_check(self, component: str, check_func: Callable[[], bool]):
        self.checks[component] = check_func
        
    def evaluate_system_health(self) -> HealthStatus:
        failures = 0
        for component, check in self.checks.items():
            try:
                if not check():
                    failures += 1
                    logger.warning(f"Health check failed for {component}")
            except Exception as e:
                failures += 1
                logger.error(f"Health check crashed for {component}: {e}")
                
        if failures == 0:
            return HealthStatus.HEALTHY
        elif failures < len(self.checks):
            return HealthStatus.DEGRADED
        return HealthStatus.UNHEALTHY
