from .models import Experiment, RolloutState
from .events import aloe_events, ALOEEvent, ALOEEventType

class RollbackManager:
    """Reverts to control if SLA drops during rollout."""
    
    def trigger_rollback(self, experiment: Experiment, reason: str):
        experiment.state = RolloutState.ROLLED_BACK
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.ROLLBACK_COMPLETED,
            experiment_id=experiment.experiment_id,
            tenant_id=experiment.tenant_id,
            payload={"reason": reason}
        ))
