from ..models import ValidationResult, ValidationCategory

class SeoValidator:
    """Rule-based evaluation for SEO metadata."""
    @staticmethod
    def validate(content: dict) -> ValidationResult:
        metadata = content.get("metadata", {})
        title = metadata.get("title", "")
        tags = metadata.get("tags", [])
        
        score = 100.0
        feedback = []
        
        if not title:
            score -= 50
            feedback.append("Missing title.")
        elif len(title) > 60:
            score -= 20
            feedback.append("Title is too long (over 60 chars).")
            
        if not tags or len(tags) < 3:
            score -= 30
            feedback.append("Needs at least 3 relevant hashtags.")
            
        return ValidationResult(
            category=ValidationCategory.SEO,
            score=max(0.0, score),
            passed=score >= 70,
            feedback=" ".join(feedback) if feedback else "SEO metadata looks great."
        )
