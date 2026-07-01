from .models import TelemetryPacket
from .events import eacp_events, EACPEvent, EACPEventType

class HealthAnalyzer:
    """Monitors metrics for anomalies."""
    
    def analyze(self, packet: TelemetryPacket) -> bool:
        if packet.metric_name == "gpu_usage_pct" and packet.value > 95.0:
            eacp_events.emit(EACPEvent(
                event_type=EACPEventType.ALERT_CREATED,
                resource_id=packet.resource_id,
                payload={"reason": "GPU Exhaustion"}
            ))
            return True
        return False
