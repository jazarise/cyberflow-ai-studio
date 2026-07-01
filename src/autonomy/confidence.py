import logging
from .models import ConfidenceLevel, RiskAssessment

logger = logging.getLogger(__name__)

class ConfidenceEvaluator:
    def __init__(self):
        pass

    def evaluate(self, success_probability: float, risk: RiskAssessment) -> tuple[float, ConfidenceLevel]:
        """Calculates a final confidence score and level."""
        score = success_probability * 100.0
        
        # Penalize confidence if risk is High
        if risk.operational_risk == "High" or risk.security_risk == "High":
            score -= 20.0
            
        score = max(0.0, min(100.0, score))
        
        if score >= 90.0:
            level = ConfidenceLevel.HIGH
        elif score >= 70.0:
            level = ConfidenceLevel.MEDIUM
        else:
            level = ConfidenceLevel.LOW
            
        return score, level
