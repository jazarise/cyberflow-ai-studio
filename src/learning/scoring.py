from .models import Experiment, RolloutState
from .events import aloe_events, ALOEEvent, ALOEEventType

class ScoringEngine:
    """Compares metrics to declare statistical winners."""
    
    def evaluate(self, experiment: Experiment):
        # Stub logic: candidate wins if it has lower 'latency_ms'
        ctrl_latency = experiment.control_metrics.get('latency_ms', 100.0)
        cand_latency = experiment.candidate_metrics.get('latency_ms', 100.0)
        
        experiment.is_winner = (cand_latency < ctrl_latency)
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.EXPERIMENT_COMPLETED,
            experiment_id=experiment.experiment_id,
            tenant_id=experiment.tenant_id,
            payload={"is_winner": experiment.is_winner}
        ))
