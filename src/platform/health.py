from .models import SubsystemStatus

class HealthProber:
    """Pings subsystems for their health status."""
    def ping(self, subsystem_name: str) -> SubsystemStatus:
        # Mocked ping
        return SubsystemStatus.HEALTHY
