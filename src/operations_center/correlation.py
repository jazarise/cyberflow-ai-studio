from typing import List
from .models import Anomaly, Incident, Severity
from .topology import TopologyManager
from .events import aoc_events, AOCEvent, AOCEventType

class CorrelationEngine:
    """Correlates multiple anomalies into a single incident."""
    
    def __init__(self, topology: TopologyManager):
        self.topology = topology
        
    def correlate(self, anomalies: List[Anomaly]) -> List[Incident]:
        if not anomalies:
            return []
            
        # Simplified Mock Correlation: Group anomalies by finding a common upstream service
        # If Service A depends on DB and Service B depends on DB, and all 3 are anomalous, root cause is DB.
        
        anomalous_services = set([a.service_id for a in anomalies])
        root_causes = set()
        
        for srv in anomalous_services:
            upstream = self.topology.get_upstream(srv)
            found_upstream_cause = False
            for up in upstream:
                if up in anomalous_services:
                    found_upstream_cause = True
                    break
            if not found_upstream_cause:
                root_causes.add(srv)
                
        new_incidents = []
        for rc in root_causes:
            # Find all downstream affected systems
            affected = self.topology.get_downstream(rc)
            affected.append(rc)
            affected = list(set(affected).intersection(anomalous_services))
            
            incident = Incident(
                severity=Severity.HIGH,
                affected_systems=affected,
                root_cause_service=rc,
                anomalies=[a for a in anomalies if a.service_id in affected]
            )
            new_incidents.append(incident)
            
            aoc_events.emit(AOCEvent(
                event_type=AOCEventType.INCIDENT_CREATED,
                incident_id=incident.incident_id,
                severity=incident.severity.value,
                service_id=rc,
                payload={"affected": affected}
            ))
            
        return new_incidents
