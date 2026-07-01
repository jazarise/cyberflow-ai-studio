from typing import List
from .models import DecisionContext, Alternative

class ScoringEngine:
    """Computes weighted totals for alternatives."""
    
    def score(self, context: DecisionContext, alternatives: List[Alternative]):
        # Normalize weights
        w_cost = context.preferences.get("cost_weight", 0.5)
        w_lat = context.preferences.get("latency_weight", 0.5)
        
        for alt in alternatives:
            # Simple heuristic: lower cost is better, lower latency is better
            # We invert them so higher score is better
            cost_score = 10.0 / max(alt.estimated_cost, 0.1)
            lat_score = 1000.0 / max(alt.estimated_latency_ms, 1.0)
            
            alt.score = (cost_score * w_cost) + (lat_score * w_lat)
