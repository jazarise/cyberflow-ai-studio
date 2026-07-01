import logging
from .models import KPI
from .warehouse import TimeSeriesWarehouse
from .events import analytics_events, AnalyticsEvent, AnalyticsEventType

logger = logging.getLogger(__name__)

class KPIEngine:
    def __init__(self, warehouse: TimeSeriesWarehouse):
        self.warehouse = warehouse
        
    def calculate_kpi(self, tenant_id: str, kpi_name: str, metric_name: str, target: float = None) -> KPI:
        avg_val = self.warehouse.aggregate_avg(tenant_id, metric_name)
        
        trend = "stable"
        if target:
            if avg_val > target:
                trend = "up"
            elif avg_val < target:
                trend = "down"
                
        kpi = KPI(name=kpi_name, current_value=avg_val, target_value=target, trend=trend)
        logger.info(f"Calculated KPI: {kpi_name} = {avg_val} (Trend: {trend})")
        
        analytics_events.emit(AnalyticsEvent(
            event_type=AnalyticsEventType.KPI_UPDATED,
            tenant_id=tenant_id,
            payload={"kpi": kpi.model_dump()}
        ))
        
        return kpi
