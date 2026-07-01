import time
import logging
from typing import Dict, Any, List
from .models import PlatformState
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class PlatformStateCollector:
    """Aggregates a real-time view of platform state."""
    
    def __init__(self):
        self.current_state = PlatformState()
        # In a real system, we would subscribe to EventBus for updates or poll APIs.
        
    def collect_state(self) -> PlatformState:
        """Collects the current state of the platform."""
        # MOCK data collection
        # e.g., fetching from EventBus, Dispatcher, queues, metrics, etc.
        logger.debug("Collecting platform state...")
        
        self.current_state = PlatformState(
            timestamp=time.time(),
            version=self.current_state.version + 1,
            queue_depth={"render_queue": 150, "publish_queue": 5},
            api_latency_ms={"core_api": 45.2, "ai_api": 1200.5},
            gpu_utilization_pct=85.0,
            ai_cost_usd=125.50,
            failed_jobs_count=3,
            security_alerts=[],
            pending_reviews=12,
            storage_capacity_pct=65.0
        )
        
        # Determine if a situation is detected
        self._analyze_situation(self.current_state)
        
        return self.current_state

    def _analyze_situation(self, state: PlatformState):
        """Basic situation analysis triggering events."""
        situations = []
        
        if state.queue_depth.get("render_queue", 0) > 100:
            situations.append("High render queue depth")
            
        if state.failed_jobs_count > 0:
            situations.append("Failed jobs detected")
            
        if state.security_alerts:
            situations.append("Security alerts active")
            
        for situation in situations:
            autonomy_events.emit(AutonomyEvent(
                event_type=AutonomyEventType.SITUATION_DETECTED,
                payload={"situation": situation, "state_version": state.version}
            ))
            logger.info(f"Situation detected: {situation}")

