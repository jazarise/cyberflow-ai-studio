import logging
import time
from typing import Dict, Any, Optional
from .models import PlatformStateSnapshot, Scenario, SimulationResult
from .events import twin_events, TwinEvent, TwinEventType

logger = logging.getLogger(__name__)

class SimulationEngine:
    """Executes scenarios to project state forward."""
    
    def __init__(self, twin_instance):
        self.twin = twin_instance

    def run_simulation(self, scenario: Scenario, base_snapshot_id: Optional[str] = None) -> SimulationResult:
        logger.info(f"Starting simulation for scenario: {scenario.name}")
        
        start_time = time.time()
        twin_events.emit(TwinEvent(
            event_type=TwinEventType.SIMULATION_STARTED,
            scenario_id=scenario.scenario_id
        ))
        
        # 1. Clone base state
        sim_state = self.twin.clone_state(base_snapshot_id)
        if not sim_state:
            raise ValueError("Base state not found for simulation.")
            
        base_id = sim_state.snapshot_id
        
        # 2. Apply Scenario Parameters
        side_effects = []
        cost_delta = 0.0
        success_prob = 1.0
        expected_outcomes = {}
        
        if scenario.parameters.get("action") == "scale_up":
            target = scenario.parameters.get("component")
            amount = scenario.parameters.get("amount", 0)
            if target in sim_state.components:
                comp = sim_state.components[target]
                comp.capacity.gpu_count += amount
                # MOCK outcome: utilization drops, queue drops
                comp.utilization_pct = max(10.0, comp.utilization_pct - (amount * 5.0))
                if "queue_depth" in comp.metrics:
                    comp.metrics["queue_depth"] = max(0, comp.metrics["queue_depth"] - (amount * 20))
                side_effects.append(f"Scaled {target} capacity by {amount}.")
                cost_delta = amount * 1.50 # Assume $1.50 per unit
                expected_outcomes["new_utilization"] = comp.utilization_pct
                
        elif scenario.parameters.get("action") == "increase_load":
            multiplier = scenario.parameters.get("multiplier", 1.0)
            for target in scenario.target_components:
                if target in sim_state.components:
                    comp = sim_state.components[target]
                    comp.utilization_pct = min(100.0, comp.utilization_pct * multiplier)
                    if comp.utilization_pct == 100.0:
                        side_effects.append(f"{target} saturated at 100% utilization.")
                        success_prob = 0.4
                        
        elif scenario.parameters.get("action") == "inject_failure":
            target = scenario.parameters.get("component")
            if target in sim_state.components:
                comp = sim_state.components[target]
                comp.status = "failed"
                comp.utilization_pct = 0.0
                side_effects.append(f"{target} marked as failed.")
                success_prob = 0.1
                
        # 3. Finalize simulation state
        self.twin.update_state(sim_state) # Record the simulated state in history
        
        duration = time.time() - start_time
        
        result = SimulationResult(
            scenario_id=scenario.scenario_id,
            baseline_snapshot_id=base_id,
            simulated_snapshot_id=sim_state.snapshot_id,
            expected_outcomes=expected_outcomes,
            resource_consumption={"compute": cost_delta},
            cost_delta_usd=cost_delta,
            confidence_interval=(max(0.0, success_prob - 0.1), min(1.0, success_prob + 0.1)),
            side_effects=side_effects,
            success_probability=success_prob
        )
        
        twin_events.emit(TwinEvent(
            event_type=TwinEventType.SIMULATION_COMPLETED,
            scenario_id=scenario.scenario_id,
            simulation_id=result.simulation_id,
            duration_sec=duration,
            prediction_confidence=success_prob,
            payload={"cost_delta": cost_delta}
        ))
        
        logger.info(f"Simulation {result.simulation_id} completed in {duration:.2f}s.")
        return result
