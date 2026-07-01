import pytest
from src.quality.models import ValidationResult, ValidationCategory
from src.quality.scoring import ScoringEngine
from src.quality.engine import QAEngine
from src.quality.validators.seo import SeoValidator

def test_scoring_engine():
    results = [
        ValidationResult(category=ValidationCategory.TECHNICAL, score=100.0, passed=True, feedback=""),
        ValidationResult(category=ValidationCategory.ENGAGEMENT, score=100.0, passed=True, feedback=""),
        ValidationResult(category=ValidationCategory.SEO, score=100.0, passed=True, feedback=""),
        ValidationResult(category=ValidationCategory.BRANDING, score=100.0, passed=True, feedback=""),
    ]
    report = ScoringEngine.calculate_report(results)
    assert report.passed == True
    assert report.overall_score == 100.0

def test_seo_validator():
    bad_content = {"metadata": {"title": "very long title"*10, "tags": []}}
    result = SeoValidator.validate(bad_content)
    assert result.passed == False
    assert result.score < 70
    
    good_content = {"metadata": {"title": "Short title", "tags": ["#1", "#2", "#3"]}}
    result2 = SeoValidator.validate(good_content)
    assert result2.passed == True
    assert result2.score == 100.0

def test_qa_engine_regeneration():
    engine = QAEngine(max_retries=2)
    
    # Start with content that fails Engagement and Branding
    bad_content = {
        "script": "today we will talk about something.",
        "metadata": {"title": "Short title", "tags": ["#1", "#2", "#3"]}
    }
    
    passed, final_content, report = engine.evaluate_and_refine(bad_content)
    
    # After regeneration, it should pass
    assert passed == True
    assert "Did you know" in final_content["script"]
    assert "subscribe" in final_content["script"].lower()
    
def test_qa_engine_exhaustion():
    engine = QAEngine(max_retries=0) # No retries allowed
    
    bad_content = {
        "script": "today we will talk about something.",
        "metadata": {"title": "Short title", "tags": ["#1", "#2", "#3"]}
    }
    
    passed, _, report = engine.evaluate_and_refine(bad_content)
    assert passed == False
