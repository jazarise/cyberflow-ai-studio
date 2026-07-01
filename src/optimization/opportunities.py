import logging
from typing import List
from .models import OptimizationOpportunity
from .analyzer import PlatformAnalyzer
from .events import aoe_events, AOEEvent, AOEEventType

logger = logging.getLogger(__name__)

class OpportunityDetector:
    """Identifies optimization opportunities based on telemetry."""
    
    def __init__(self, analyzer: PlatformAnalyzer):
        self.analyzer = analyzer

    def detect_opportunities(self) -> List[OptimizationOpportunity]:
        snapshots = self.analyzer.get_latest_snapshots()
        opportunities = []
        
        # Rule 1: High AI Cost
        if snapshots.get("ai_model_hub.cost_per_request", 0) > 0.03:
            opp = OptimizationOpportunity(
                description="High average AI request cost detected.",
                target_component="ai_model_hub",
                metric_name="cost_per_request",
                current_value=snapshots["ai_model_hub.cost_per_request"],
                threshold_value=0.03
            )
            opportunities.append(opp)
            self._emit_event(opp)
            
        # Rule 2: Low Cache Hit Rate
        if snapshots.get("cache.hit_rate", 1.0) < 0.20:
            opp = OptimizationOpportunity(
                description="Cache hit rate is critically low.",
                target_component="cache_manager",
                metric_name="hit_rate",
                current_value=snapshots["cache.hit_rate"],
                threshold_value=0.20
            )
            opportunities.append(opp)
            self._emit_event(opp)
            
        return opportunities

    def _emit_event(self, opp: OptimizationOpportunity):
        logger.info(f"Opportunity detected: {opp.description}")
        aoe_events.emit(AOEEvent(
            event_type=AOEEventType.OPTIMIZATION_DETECTED,
            optimization_id=opp.opportunity_id,
            target_component=opp.target_component,
            payload={"metric": opp.metric_name, "current": opp.current_value}
        ))
