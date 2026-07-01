from .models import TelemetryPacket
from .events import eacp_events, EACPEvent, EACPEventType

class TelemetryCollector:
    """Sink for metrics."""
    
    def ingest(self, packet: TelemetryPacket):
        eacp_events.emit(EACPEvent(
            event_type=EACPEventType.TELEMETRY_RECEIVED,
            resource_id=packet.resource_id,
            payload={"metric": packet.metric_name, "value": packet.value}
        ))
