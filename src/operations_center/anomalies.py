from typing import List, Dict
from .models import PlatformMetric, Anomaly
from .events import aoc_events, AOCEvent, AOCEventType

class AnomalyDetector:
    """Detects spikes and thresholds in telemetry."""
    
    def __init__(self):
        self.thresholds = {
            "cpu_usage": 90.0,
            "api_latency": 2.0, # seconds
            "queue_depth": 1000
        }
        self.active_anomalies: List[Anomaly] = []
        
    def analyze(self, metrics: List[PlatformMetric]) -> List[Anomaly]:
        new_anomalies = []
        for metric in metrics:
            limit = self.thresholds.get(metric.metric_name)
            if limit and metric.value > limit:
                anomaly = Anomaly(
                    service_id=metric.service_id,
                    description=f"{metric.metric_name} exceeded threshold: {metric.value} > {limit}"
                )
                self.active_anomalies.append(anomaly)
                new_anomalies.append(anomaly)
                
                aoc_events.emit(AOCEvent(
                    event_type=AOCEventType.ANOMALY_DETECTED,
                    service_id=anomaly.service_id,
                    payload={"description": anomaly.description}
                ))
        return new_anomalies
