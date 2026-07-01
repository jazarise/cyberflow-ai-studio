from .topology import TopologyManager
from .events import aoc_events, AOCEvent, AOCEventType

class HealthMonitor:
    """Aggregates telemetry into node health."""
    
    def __init__(self, topology: TopologyManager):
        self.topology = topology
        
    def set_health(self, service_id: str, is_healthy: bool):
        if service_id in self.topology.nodes:
            node = self.topology.nodes[service_id]
            if node.is_healthy != is_healthy:
                node.is_healthy = is_healthy
                aoc_events.emit(AOCEvent(
                    event_type=AOCEventType.HEALTH_UPDATED if is_healthy else AOCEventType.SERVICE_DEGRADED,
                    service_id=service_id,
                    payload={"is_healthy": is_healthy}
                ))
