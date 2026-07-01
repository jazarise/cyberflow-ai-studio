from typing import List, Optional
from .models import Incident, ActionRecommendation
from .playbooks import PlaybookRegistry
from .events import aoc_events, AOCEvent, AOCEventType

class RecommendationEngine:
    """Proposes the best playbook for an incident."""
    
    def __init__(self, playbooks: PlaybookRegistry):
        self.playbooks = playbooks
        
    def recommend(self, incident: Incident) -> Optional[ActionRecommendation]:
        # Mock logic
        playbook = None
        if "cpu" in str(incident.anomalies).lower():
            playbook = self.playbooks.get_playbook("scale_up")
            
        if playbook:
            rec = ActionRecommendation(
                incident_id=incident.incident_id,
                playbook=playbook,
                confidence=0.9,
                expected_impact="Alleviate CPU pressure by scaling horizontally."
            )
            aoc_events.emit(AOCEvent(
                event_type=AOCEventType.PLAYBOOK_SELECTED,
                incident_id=incident.incident_id,
                payload={"playbook_id": playbook.playbook_id}
            ))
            return rec
            
        return None
