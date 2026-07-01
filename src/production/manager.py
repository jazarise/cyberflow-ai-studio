import logging
from .health import HealthMonitor
from .resilience import CircuitBreaker
from .backups import BackupManager

logger = logging.getLogger(__name__)

class ProductionManager:
    """Facade orchestrating production reliability, DR, and health."""
    
    def __init__(self):
        self.health = HealthMonitor()
        self.backups = BackupManager()
        
        # Pre-configured circuit breakers for volatile subsystems
        self.circuits = {
            "renderer": CircuitBreaker(name="renderer", failure_threshold=2, recovery_timeout_sec=1),
            "ai_provider": CircuitBreaker(name="ai_provider", failure_threshold=3, recovery_timeout_sec=5)
        }
