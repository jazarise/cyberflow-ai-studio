from typing import List
from .models import Alternative

class ConfidenceScorer:
    """Assigns statistical confidence percentage to the decision."""
    
    def score(self, selected: Alternative, alternatives: List[Alternative]) -> float:
        if len(alternatives) <= 1:
            return 1.0
            
        # Simplified: ratio of top score to sum of all scores
        total = sum(a.score for a in alternatives)
        if total == 0:
            return 0.0
            
        return selected.score / total
