from ..models import ValidationResult, ValidationCategory

class BrandingValidator:
    """Rule-based evaluation for branding consistency."""
    @staticmethod
    def validate(content: dict) -> ValidationResult:
        script = content.get("script", "").lower()
        
        if "subscribe" not in script and "follow" not in script:
            return ValidationResult(
                category=ValidationCategory.BRANDING,
                score=65.0,
                passed=False,
                feedback="Missing call to action (subscribe/follow) at the end."
            )
            
        return ValidationResult(
            category=ValidationCategory.BRANDING,
            score=100.0,
            passed=True,
            feedback="Brand voice and CTAs are present."
        )
