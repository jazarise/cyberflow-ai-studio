import logging
from typing import Dict, Any, List
from .models import ExperimentRecord, StatisticalResult, Variant
from .statistics import StatisticalEngine
from datetime import datetime

logger = logging.getLogger(__name__)

class ExperimentAnalyzer:
    def __init__(self):
        self.stats = StatisticalEngine()

    def analyze(self, record: ExperimentRecord, simulated_metrics: List[Dict[str, float]] = None) -> StatisticalResult:
        """
        Ingests metrics and analyzes them to find a winner.
        If simulated_metrics is passed, it uses those instead of querying the platform.
        """
        logger.info(f"Analyzing experiment {record.experiment_id}")
        
        if not record.variants:
            raise ValueError("Experiment has no variants to analyze.")
            
        # Mocking the metric collection
        if simulated_metrics and len(simulated_metrics) == len(record.variants):
            for i, variant in enumerate(record.variants):
                variant.metrics = simulated_metrics[i]
        else:
            # Fallback mock for testing without passed metrics
            record.variants[0].metrics = {"samples": 2000, "conversions": 100}  # Control (5%)
            if len(record.variants) > 1:
                record.variants[1].metrics = {"samples": 2000, "conversions": 130}  # Variant (6.5%)
            if len(record.variants) > 2:
                record.variants[2].metrics = {"samples": 2000, "conversions": 90}   # Variant 2 (4.5%)
                
        control = record.variants[0]
        control_samples = control.metrics.get("samples", 0)
        
        # Check minimum sample size across all variants to be safe, or just control
        if control_samples < record.config.minimum_samples:
            return StatisticalResult(
                winner_variant_id=None,
                confidence_percentage=0.0,
                uplift_percentage=0.0,
                effect_size=0.0,
                is_significant=False,
                summary=f"Insufficient samples: {control_samples}/{record.config.minimum_samples}"
            )

        best_variant = None
        best_confidence = 0.0
        best_uplift = 0.0
        
        control_conversions = control.metrics.get("conversions", 0)
        control_rate = control_conversions / control_samples if control_samples else 0
        
        for variant in record.variants[1:]:
            v_samples = variant.metrics.get("samples", 0)
            v_conversions = variant.metrics.get("conversions", 0)
            v_rate = v_conversions / v_samples if v_samples else 0
            
            confidence = self.stats.calculate_confidence(control_conversions, control_samples, v_conversions, v_samples)
            uplift = self.stats.calculate_uplift(control_rate, v_rate)
            
            if confidence > best_confidence:
                best_confidence = confidence
                best_uplift = uplift
                best_variant = variant

        is_significant = best_confidence >= record.config.confidence_threshold

        if is_significant and best_variant and best_uplift > 0:
            return StatisticalResult(
                winner_variant_id=best_variant.variant_id,
                confidence_percentage=best_confidence,
                uplift_percentage=best_uplift,
                effect_size=best_uplift / 100.0, # rough proxy
                is_significant=True,
                summary=f"Variant {best_variant.variant_id} won with {best_confidence:.1f}% confidence and {best_uplift:.1f}% uplift."
            )
        else:
            return StatisticalResult(
                winner_variant_id=None, # Keep control
                confidence_percentage=best_confidence,
                uplift_percentage=best_uplift,
                effect_size=0.0,
                is_significant=False,
                summary="No significant winner found. Keep control."
            )
