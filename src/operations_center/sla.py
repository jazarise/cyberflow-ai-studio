import time
from typing import List
from .models import Incident, IncidentState, SLAConfig
from .events import aoc_events, AOCEvent, AOCEventType

class SLAMonitor:
    """Tracks MTTR against SLAs."""
    
    def __init__(self, configs: List[SLAConfig]):
        self.configs = {c.service_id: c for c in configs}
        
    def check_slas(self, active_incidents: List[Incident]):
        now = time.time()
        for incident in active_incidents:
            if incident.root_cause_service in self.configs:
                config = self.configs[incident.root_cause_service]
                duration = now - incident.created_at
                if duration > config.max_mttr_seconds:
                    aoc_events.emit(AOCEvent(
                        event_type=AOCEventType.SLA_BREACHED,
                        incident_id=incident.incident_id,
                        service_id=incident.root_cause_service,
                        payload={"duration": duration, "max_allowed": config.max_mttr_seconds}
                    ))
