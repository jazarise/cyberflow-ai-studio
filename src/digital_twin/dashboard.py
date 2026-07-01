import logging
from typing import Dict, Any
from .twin import DigitalTwin

logger = logging.getLogger(__name__)

class TwinDashboard:
    """Formats twin data for the UI/Operations Center."""
    
    def __init__(self, twin: DigitalTwin):
        self.twin = twin

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Prepares a snapshot of the twin's health and simulation history."""
        state = self.twin.get_current_state()
        return {
            "is_synchronized": state is not None,
            "version": state.version if state else 0,
            "components_count": len(state.components) if state else 0,
            "history_depth": len(self.twin.history),
            "status": "Healthy" if state else "Awaiting Sync"
        }
