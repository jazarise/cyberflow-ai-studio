import pytest
from unittest.mock import patch, MagicMock
from src.quality.engine import QAEngine
from src.ai.schemas import ScriptContent
from src.quality.validators.core import ValidatorResponse

@pytest.fixture
def sample_script():
    return ScriptContent(
        title="What is DHCP?",
        hook="Have you ever wondered how your phone gets an IP address?",
        body=["DHCP does it.", "It is cool."],
        cta="Subscribe for more!",
        keywords=["dhcp", "ip"],
        visuals=["Router"]
    )

@patch("src.quality.validators.core.GeminiClient")
def test_qa_engine_approved(mock_client_cls, sample_script):
    mock_instance = MagicMock()
    mock_client_cls.return_value = mock_instance
    
    # Mock returning a high score for all validators
    mock_instance.generate_structured_output.return_value = ValidatorResponse(
        score=95,
        feedback="Great job!"
    )
    
    engine = QAEngine()
    scorecard, results = engine.evaluate(sample_script)
    
    assert scorecard.overall == 95
    assert scorecard.technical == 95
    assert scorecard.education == 95
    assert scorecard.approved is True
    assert len(results) == 5

@patch("src.quality.validators.core.GeminiClient")
def test_qa_engine_rejected(mock_client_cls, sample_script):
    mock_instance = MagicMock()
    mock_client_cls.return_value = mock_instance
    
    # Mock returning a low score for all validators
    mock_instance.generate_structured_output.return_value = ValidatorResponse(
        score=60,
        feedback="Needs work."
    )
    
    engine = QAEngine(passing_threshold=85)
    scorecard, results = engine.evaluate(sample_script)
    
    assert scorecard.overall == 60
    assert scorecard.approved is False
