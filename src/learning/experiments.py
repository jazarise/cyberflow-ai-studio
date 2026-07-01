from .models import Experiment, OptimizationProposal, RolloutState
from .events import aloe_events, ALOEEvent, ALOEEventType

class ExperimentManager:
    """Handles A/B testing setup."""
    
    def start_experiment(self, proposal: OptimizationProposal) -> Experiment:
        exp = Experiment(
            proposal_id=proposal.proposal_id,
            tenant_id=proposal.tenant_id,
            state=RolloutState.EXPERIMENTING
        )
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.EXPERIMENT_STARTED,
            experiment_id=exp.experiment_id,
            tenant_id=exp.tenant_id
        ))
        
        return exp
