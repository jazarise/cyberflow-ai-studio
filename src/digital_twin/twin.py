import logging
from typing import Dict, List, Optional
from .models import PlatformStateSnapshot
from .events import twin_events, TwinEvent, TwinEventType

logger = logging.getLogger(__name__)

class DigitalTwin:
    """Core class representing the Digital Twin of the CyberFlow platform."""
    
    def __init__(self):
        self.current_state: Optional[PlatformStateSnapshot] = None
        self.history: Dict[str, PlatformStateSnapshot] = {}
        self.version_counter = 0

    def update_state(self, new_state: PlatformStateSnapshot):
        """Receives a new state snapshot from the Synchronizer."""
        self.version_counter += 1
        new_state.version = self.version_counter
        
        if self.current_state:
            self.history[self.current_state.snapshot_id] = self.current_state
            
        self.current_state = new_state
        logger.info(f"Digital Twin updated to version {self.version_counter} (Snapshot ID: {new_state.snapshot_id})")

    def get_current_state(self) -> Optional[PlatformStateSnapshot]:
        return self.current_state

    def get_historical_state(self, snapshot_id: str) -> Optional[PlatformStateSnapshot]:
        return self.history.get(snapshot_id)

    def clone_state(self, base_snapshot_id: Optional[str] = None) -> Optional[PlatformStateSnapshot]:
        """Deep clones a state for simulation purposes."""
        state_to_clone = self.history.get(base_snapshot_id) if base_snapshot_id else self.current_state
        if not state_to_clone:
            return None
        # In a real system, deep copy components. Pydantic copy handles this well.
        return state_to_clone.model_copy(deep=True)
