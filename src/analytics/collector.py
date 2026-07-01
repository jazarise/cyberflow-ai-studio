import logging
from typing import Dict, Any
from .models import MetricPoint
from .warehouse import TimeSeriesWarehouse
from .events import analytics_events, AnalyticsEvent, AnalyticsEventType

logger = logging.getLogger(__name__)

class TelemetryCollector:
    """Subscribes to system events and transforms them into standard metrics."""
    
    def __init__(self, warehouse: TimeSeriesWarehouse):
        self.warehouse = warehouse
        
    def collect(self, tenant_id: str, metric_name: str, value: float, tags: Dict[str, str] = None):
        point = MetricPoint(
            tenant_id=tenant_id,
            name=metric_name,
            value=value,
            tags=tags or {}
        )
        
        self.warehouse.insert(point)
        logger.debug(f"Collected metric: {metric_name}={value} (Tenant: {tenant_id})")
        
        analytics_events.emit(AnalyticsEvent(
            event_type=AnalyticsEventType.METRIC_COLLECTED,
            tenant_id=tenant_id,
            payload={"metric_name": metric_name, "value": value}
        ))
