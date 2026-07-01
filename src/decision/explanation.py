from typing import List
from .models import Alternative, DecisionExplanation

class ExplanationGenerator:
    """Formats reasoning into human-readable text."""
    
    def generate(self, selected: Alternative, alternatives: List[Alternative], policies: List[str]) -> DecisionExplanation:
        rejected = [a.alternative_id for a in alternatives if a.alternative_id != selected.alternative_id]
        
        reasoning = f"Selected '{selected.name}' because it scored highest ({selected.score:.2f}) given current cost and latency weights."
        
        return DecisionExplanation(
            selected_alternative_id=selected.alternative_id,
            rejected_alternatives=rejected,
            reasoning=reasoning,
            policies_evaluated=policies
        )
