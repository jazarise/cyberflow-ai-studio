from typing import List
from .models import Alternative

class DecisionOptimizer:
    """Mathematically selects the best candidate."""
    
    def select_best(self, alternatives: List[Alternative]) -> Alternative:
        if not alternatives:
            raise ValueError("No alternatives provided.")
            
        # Sort descending by score
        sorted_alts = sorted(alternatives, key=lambda x: x.score, reverse=True)
        return sorted_alts[0]
