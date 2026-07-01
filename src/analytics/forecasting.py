import logging
from .models import ForecastResult
from .warehouse import TimeSeriesWarehouse
from .events import analytics_events, AnalyticsEvent, AnalyticsEventType

logger = logging.getLogger(__name__)

class PredictionEngine:
    def __init__(self, warehouse: TimeSeriesWarehouse):
        self.warehouse = warehouse
        
    def forecast(self, tenant_id: str, metric_name: str) -> ForecastResult:
        # Mock logic: Linear extrapolation based on average
        avg = self.warehouse.aggregate_avg(tenant_id, metric_name)
        
        # Predict a 15% increase over 30 days
        predicted = avg * 1.15
        confidence = 0.85
        
        result = ForecastResult(
            metric_name=metric_name,
            predicted_value_next_30d=predicted,
            confidence=confidence
        )
        
        logger.info(f"Forecast for {metric_name}: Next 30d expected {predicted:.2f}")
        
        analytics_events.emit(AnalyticsEvent(
            event_type=AnalyticsEventType.FORECAST_GENERATED,
            tenant_id=tenant_id,
            payload=result.model_dump()
        ))
        
        return result
