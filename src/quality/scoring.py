from typing import List
from .models import QualityReport, ValidationResult

class ScoringEngine:
    WEIGHTS = {
        "technical": 0.40,
        "engagement": 0.30,
        "seo": 0.15,
        "branding": 0.15,
    }
    
    PASSING_THRESHOLD = 85.0
    MIN_CATEGORY_SCORE = 70.0

    @classmethod
    def calculate_report(cls, results: List[ValidationResult]) -> QualityReport:
        report = QualityReport()
        total_score = 0.0
        weight_sum = 0.0
        
        for res in results:
            weight = cls.WEIGHTS.get(res.category.value, 0)
            total_score += (res.score * weight)
            weight_sum += weight
            report.results[res.category] = res
            
            if res.score < cls.MIN_CATEGORY_SCORE:
                res.passed = False
                
        if weight_sum > 0:
            report.overall_score = total_score / weight_sum
            
        report.passed = report.overall_score >= cls.PASSING_THRESHOLD and all(r.passed for r in results)
        return report
