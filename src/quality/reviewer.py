from .models import QualityReport
from .scoring import ScoringEngine
from .validators import TechnicalValidator, EngagementValidator, SeoValidator, BrandingValidator

class Reviewer:
    @staticmethod
    def run_qa_pass(content: dict) -> QualityReport:
        results = [
            TechnicalValidator.validate(content),
            EngagementValidator.validate(content),
            SeoValidator.validate(content),
            BrandingValidator.validate(content)
        ]
        return ScoringEngine.calculate_report(results)
