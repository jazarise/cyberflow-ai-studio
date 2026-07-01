import logging
from .warehouse import TimeSeriesWarehouse
from .events import analytics_events, AnalyticsEvent, AnalyticsEventType

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self, warehouse: TimeSeriesWarehouse):
        self.warehouse = warehouse
        self.deviation_threshold = 2.0  # e.g., 200% spike
        
    def check_for_anomalies(self, tenant_id: str, metric_name: str, new_value: float) -> bool:
        historical_avg = self.warehouse.aggregate_avg(tenant_id, metric_name)
        
        if historical_avg == 0:
            return False
            
        ratio = new_value / historical_avg
        if ratio >= self.deviation_threshold:
            logger.warning(f"Anomaly Detected! {metric_name} is {ratio:.1f}x the historical average.")
            
            analytics_events.emit(AnalyticsEvent(
                event_type=AnalyticsEventType.ANOMALY_DETECTED,
                tenant_id=tenant_id,
                payload={"metric_name": metric_name, "value": new_value, "historical_avg": historical_avg}
            ))
            return True
            
        return False
