import logging
from typing import List
from .twin import DigitalTwin
from .models import Scenario
from .simulation import SimulationEngine

logger = logging.getLogger(__name__)

class FailureInjector:
    """Injects controlled failures into the twin to observe recovery times."""
    
    def __init__(self, twin: DigitalTwin, simulator: SimulationEngine):
        self.twin = twin
        self.simulator = simulator

    def inject_failure(self, component_id: str) -> dict:
        """Creates and runs a failure scenario for a specific component."""
        logger.warning(f"Injecting virtual failure into component: {component_id}")
        
        scenario = Scenario(
            name=f"Failure: {component_id}",
            description=f"Simulates a crash of {component_id}",
            parameters={"action": "inject_failure", "component": component_id},
            target_components=[component_id]
        )
        
        result = self.simulator.run_simulation(scenario)
        return {
            "component": component_id,
            "simulation_id": result.simulation_id,
            "impacted_success_probability": result.success_probability,
            "side_effects": result.side_effects
        }
