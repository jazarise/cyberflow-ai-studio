from ..models import ValidationResult, ValidationCategory

class EngagementValidator:
    """Mock implementation: In production, this would call Gemini to evaluate the hook."""
    @staticmethod
    def validate(content: dict) -> ValidationResult:
        script = content.get("script", "")
        
        # Simple heuristic check: hook must not start with boring words
        boring_starts = ["in this video", "today we will talk about"]
        lower_script = script.lower()
        
        if any(lower_script.startswith(b) for b in boring_starts):
            return ValidationResult(
                category=ValidationCategory.ENGAGEMENT,
                score=60.0,
                passed=False,
                feedback="Hook is too generic. Start with a question or surprising fact."
            )
            
        return ValidationResult(
            category=ValidationCategory.ENGAGEMENT,
            score=90.0,
            passed=True,
            feedback="Strong hook detected."
        )
