import time
from typing import Dict, List
from .models import Incident, IncidentState
from .events import aoc_events, AOCEvent, AOCEventType

class IncidentManager:
    """Manages the lifecycle of correlated incidents."""
    
    def __init__(self):
        self.active_incidents: Dict[str, Incident] = {}
        self.resolved_incidents: List[Incident] = []
        
    def add_incident(self, incident: Incident):
        self.active_incidents[incident.incident_id] = incident
        
    def resolve_incident(self, incident_id: str):
        if incident_id in self.active_incidents:
            incident = self.active_incidents.pop(incident_id)
            incident.state = IncidentState.RESOLVED
            incident.resolved_at = time.time()
            self.resolved_incidents.append(incident)
            
            aoc_events.emit(AOCEvent(
                event_type=AOCEventType.INCIDENT_RESOLVED,
                incident_id=incident.incident_id,
                service_id=incident.root_cause_service
            ))
