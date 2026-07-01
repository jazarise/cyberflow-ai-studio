from typing import List
from .models import PlatformMetric
from .anomalies import AnomalyDetector
from .correlation import CorrelationEngine
from .incidents import IncidentManager
from .recommendations import RecommendationEngine
from .approvals import ApprovalManager
from .execution import PlaybookExecutor

class OperationsScheduler:
    """Orchestrates the entire operations loop."""
    
    def __init__(self, detector: AnomalyDetector, correlator: CorrelationEngine, incidents: IncidentManager, recommender: RecommendationEngine, approvals: ApprovalManager, executor: PlaybookExecutor):
        self.detector = detector
        self.correlator = correlator
        self.incidents = incidents
        self.recommender = recommender
        self.approvals = approvals
        self.executor = executor
        
    def run_cycle(self, metrics: List[PlatformMetric]):
        # 1. Detect
        anomalies = self.detector.analyze(metrics)
        if not anomalies:
            return
            
        # 2. Correlate
        new_incidents = self.correlator.correlate(anomalies)
        
        # 3. Mitigate
        for inc in new_incidents:
            self.incidents.add_incident(inc)
            
            rec = self.recommender.recommend(inc)
            if rec and self.approvals.is_approved(rec):
                success = self.executor.execute(rec)
                if success:
                    self.incidents.resolve_incident(inc.incident_id)
