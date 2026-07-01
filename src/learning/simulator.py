from .models import Experiment, RolloutState
from .events import aloe_events, ALOEEvent, ALOEEventType

class DigitalTwinSimulator:
    """Hooks into Digital Twin to dry-run changes before live A/B."""
    
    def run_simulation(self, experiment: Experiment):
        experiment.state = RolloutState.SIMULATING
        
        # Stub simulation success
        experiment.state = RolloutState.PENDING
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.SIMULATION_COMPLETED,
            experiment_id=experiment.experiment_id,
            tenant_id=experiment.tenant_id
        ))
