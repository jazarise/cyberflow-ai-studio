import logging
from typing import List
from .models import Recommendation
from .events import analytics_events, AnalyticsEvent, AnalyticsEventType

logger = logging.getLogger(__name__)

class RecommendationEngine:
    """Generates actionable insights from KPIs and anomalies."""
    
    def generate(self, tenant_id: str, context: dict) -> List[Recommendation]:
        recs = []
        
        # Example logic mapping anomalies to recommendations
        if context.get("queue_anomaly"):
            recs.append(Recommendation(
                title="Increase Render Workers",
                description="Your render queue is experiencing a 200% spike.",
                estimated_impact="Reduces queue latency by 45%"
            ))
            
        for r in recs:
            logger.info(f"Recommendation generated: {r.title}")
            analytics_events.emit(AnalyticsEvent(
                event_type=AnalyticsEventType.RECOMMENDATION_CREATED,
                tenant_id=tenant_id,
                payload=r.model_dump()
            ))
            
        return recs
