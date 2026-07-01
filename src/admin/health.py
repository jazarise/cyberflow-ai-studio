from typing import List
import time
from .models import SubsystemHealth, HealthState
from .events import admin_events, AdminEvent, AdminEventType

class HealthMonitor:
    def __init__(self):
        # We would typically inject references to DB clients, Redis, etc.
        # For the MVP, we mock these states.
        self.mock_states = {
            "API": HealthState.HEALTHY,
            "Database": HealthState.HEALTHY,
            "Renderer": HealthState.DEGRADED,
            "Gemini": HealthState.HEALTHY,
            "Instagram": HealthState.OFFLINE
        }

    def check_all(self) -> List[SubsystemHealth]:
        results = []
        for name, state in self.mock_states.items():
            msg = "Operational" if state == HealthState.HEALTHY else ("Busy" if state == HealthState.DEGRADED else "Connection refused")
            
            health = SubsystemHealth(
                name=name,
                state=state,
                message=msg
            )
            results.append(health)
            
        admin_events.emit(AdminEvent(
            event_type=AdminEventType.SYSTEM_HEALTH_UPDATED,
            payload={"health_results": [h.model_dump() for h in results]}
        ))
        
        return results

    def set_mock_state(self, name: str, state: HealthState):
        """Helper for testing alert generation."""
        self.mock_states[name] = state
