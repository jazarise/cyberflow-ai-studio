import math
import logging

logger = logging.getLogger(__name__)

class StatisticalEngine:
    def __init__(self):
        pass

    def calculate_confidence(self, control_conversions: int, control_samples: int,
                           variant_conversions: int, variant_samples: int) -> float:
        """
        Calculates the statistical confidence of the variant beating the control.
        Uses a basic two-proportion z-test.
        """
        if control_samples == 0 or variant_samples == 0:
            return 0.0

        p1 = control_conversions / control_samples
        p2 = variant_conversions / variant_samples
        
        # Pooled proportion
        p_pool = (control_conversions + variant_conversions) / (control_samples + variant_samples)
        
        if p_pool == 0 or p_pool == 1:
            return 0.0
            
        standard_error = math.sqrt(p_pool * (1 - p_pool) * (1/control_samples + 1/variant_samples))
        if standard_error == 0:
            return 0.0
            
        z_score = (p2 - p1) / standard_error
        
        # Approximation of CDF for normal distribution
        confidence = 0.5 * (1 + math.erf(z_score / math.sqrt(2)))
        return confidence * 100.0

    def calculate_uplift(self, control_rate: float, variant_rate: float) -> float:
        if control_rate == 0:
            return 0.0
        return ((variant_rate - control_rate) / control_rate) * 100.0
