import logging
from typing import Dict, List
from .models import Scenario
from .events import twin_events, TwinEvent, TwinEventType

logger = logging.getLogger(__name__)

class ScenarioBuilder:
    """Creates and manages reusable simulation scenarios."""
    
    def __init__(self):
        self.scenarios: Dict[str, Scenario] = {}
        self._initialize_defaults()

    def _initialize_defaults(self):
        self.add_scenario(Scenario(
            name="Add 5 Render Workers",
            description="Scales up the render worker pool by 5 GPU instances.",
            parameters={"action": "scale_up", "component": "render_worker_pool", "amount": 5},
            target_components=["render_worker_pool"]
        ))
        
        self.add_scenario(Scenario(
            name="Traffic Spike 300%",
            description="Increases incoming API requests by 3x.",
            parameters={"action": "increase_load", "multiplier": 3.0},
            target_components=["api_server_1", "core_db"]
        ))
        
        self.add_scenario(Scenario(
            name="Switch AI Provider",
            description="Switches default AI provider to Claude.",
            parameters={"action": "switch_provider", "provider": "claude"},
            target_components=["ai_api"]
        ))

    def add_scenario(self, scenario: Scenario):
        self.scenarios[scenario.scenario_id] = scenario
        twin_events.emit(TwinEvent(
            event_type=TwinEventType.SCENARIO_CREATED,
            scenario_id=scenario.scenario_id,
            payload={"name": scenario.name}
        ))
        logger.info(f"Scenario created: {scenario.name}")

    def get_scenario(self, scenario_id: str) -> Scenario:
        return self.scenarios.get(scenario_id)

    def get_all(self) -> List[Scenario]:
        return list(self.scenarios.values())
