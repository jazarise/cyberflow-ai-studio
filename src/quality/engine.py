import logging
import concurrent.futures
from typing import Tuple, List
from src.ai.schemas import ScriptContent
from .models import QAScorecard, ValidationCategory, ValidationResult
from .validators.core import (
    TechnicalValidator, EducationalValidator, 
    EngagementValidator, BrandValidator, PlatformValidator
)

logger = logging.getLogger(__name__)

class QAEngine:
    def __init__(self, api_key: str = None, passing_threshold: int = 85):
        self.passing_threshold = passing_threshold
        self.validators = [
            TechnicalValidator(api_key=api_key),
            EducationalValidator(api_key=api_key),
            EngagementValidator(api_key=api_key),
            BrandValidator(api_key=api_key),
            PlatformValidator(api_key=api_key)
        ]
        
    def evaluate(self, script: ScriptContent) -> Tuple[QAScorecard, List[ValidationResult]]:
        logger.info(f"Starting QA evaluation for '{script.title}'")
        results = []
        
        # Run validators in parallel for speed
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_validator = {executor.submit(v.validate, script): v for v in self.validators}
            for future in concurrent.futures.as_completed(future_to_validator):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as exc:
                    logger.error(f"Validator generated an exception: {exc}")
                    # If a validator fails (e.g. rate limit), we return a 0 for it
                    results.append(ValidationResult(
                        category=future_to_validator[future].category,
                        score=0,
                        feedback=f"Validation failed due to error: {exc}"
                    ))
                    
        # Aggregate scores
        scorecard = QAScorecard()
        total_score = 0
        
        for r in results:
            total_score += r.score
            if r.category == ValidationCategory.TECHNICAL:
                scorecard.technical = r.score
            elif r.category == ValidationCategory.EDUCATIONAL:
                scorecard.education = r.score
            elif r.category == ValidationCategory.ENGAGEMENT:
                scorecard.engagement = r.score
            elif r.category == ValidationCategory.BRAND:
                scorecard.brand = r.score
            elif r.category == ValidationCategory.PLATFORM:
                scorecard.platform = r.score

        scorecard.overall = int(total_score / len(self.validators))
        scorecard.approved = scorecard.overall >= self.passing_threshold
        
        logger.info(f"QA Evaluation Complete. Overall Score: {scorecard.overall}. Approved: {scorecard.approved}")
        
        return scorecard, results
