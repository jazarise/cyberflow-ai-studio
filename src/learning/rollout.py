from .models import Experiment, RolloutState
from .events import aloe_events, ALOEEvent, ALOEEventType
from .rollback import RollbackManager

class RolloutManager:
    """Manages canary deployments and scaling."""
    
    def __init__(self, rollback_mgr: RollbackManager):
        self.rollback_mgr = rollback_mgr
        
    def promote(self, experiment: Experiment, force_fail_for_test: bool = False):
        experiment.state = RolloutState.ROLLING_OUT
        
        if force_fail_for_test:
            self.rollback_mgr.trigger_rollback(experiment, "SLA Degraded during Canary")
            return
            
        experiment.state = RolloutState.DEPLOYED
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.OPTIMIZATION_DEPLOYED,
            experiment_id=experiment.experiment_id,
            tenant_id=experiment.tenant_id
        ))
