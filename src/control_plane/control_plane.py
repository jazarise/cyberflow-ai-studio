from .registry import PlatformRegistry
from .health import HealthAnalyzer
from .telemetry import TelemetryCollector
from .autoscaling import Autoscaler
from .security import SecurityManager
from .models import ResourceNode, TelemetryPacket, AutoscalingAction

class ControlPlane:
    """Primary API for the EACP."""
    
    def __init__(self):
        self.registry = PlatformRegistry()
        self.health = HealthAnalyzer()
        self.telemetry = TelemetryCollector()
        self.autoscaler = Autoscaler()
        self.security = SecurityManager()
        
    def register_node(self, node: ResourceNode):
        self.registry.register(node)
        
    def ingest_telemetry(self, packet: TelemetryPacket):
        self.telemetry.ingest(packet)
        
        # Analyze health inline for structural demo
        has_anomaly = self.health.analyze(packet)
        
        if has_anomaly:
            # Check security before triggering auto-remediation
            node = self.registry.get_node(packet.resource_id)
            if node and self.security.validate_action("AUTO_SCALE", node.tenant_id):
                # Trigger remediation
                self.autoscaler.trigger_scale(packet.resource_id, AutoscalingAction.SCALE_UP)
