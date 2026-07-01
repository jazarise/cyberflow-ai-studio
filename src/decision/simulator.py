from .models import Alternative
from .events import adie_events, ADIEEvent, ADIEEventType

class Simulator:
    """Hooks into Digital Twin to dry-run options."""
    
    def simulate(self, alternative: Alternative) -> bool:
        # Stub simulation always passes
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.SIMULATION_COMPLETED,
            payload={"alternative_id": alternative.alternative_id, "success": True}
        ))
        return True
