from ..models import ValidationResult, ValidationCategory

class TechnicalValidator:
    """Mock implementation: In production, this would call Gemini to verify facts."""
    @staticmethod
    def validate(content: dict) -> ValidationResult:
        script = content.get("script", "")
        # Very basic mock check: fail if script is empty
        if not script:
            return ValidationResult(
                category=ValidationCategory.TECHNICAL,
                score=0,
                passed=False,
                feedback="Script is empty. Cannot verify technical accuracy."
            )
            
        # Simulate an LLM check
        return ValidationResult(
            category=ValidationCategory.TECHNICAL,
            score=95.0,
            passed=True,
            feedback="Technically sound and logically consistent."
        )
