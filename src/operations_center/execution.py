import logging
from .models import ActionRecommendation
from .events import aoc_events, AOCEvent, AOCEventType

logger = logging.getLogger(__name__)

class PlaybookExecutor:
    """Executes playbooks and emits actions."""
    
    def execute(self, recommendation: ActionRecommendation) -> bool:
        logger.info(f"Executing playbook {recommendation.playbook.name}")
        
        # MOCK EXECUTION: Emit an event that the infrastructure hypothetically listens to.
        for action in recommendation.playbook.actions:
            aoc_events.emit(AOCEvent(
                event_type=AOCEventType.ACTION_EXECUTED,
                incident_id=recommendation.incident_id,
                payload={"action": action}
            ))
            
        return True
