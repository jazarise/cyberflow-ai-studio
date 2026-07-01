import pytest
from src.release.manager import ReleaseManager, ReleaseBlocked

def test_successful_release():
    manager = ReleaseManager()
    
    # Run the release pipeline
    candidate = manager.cut_release("1.0.0")
    
    # Assert validation passes
    assert candidate.version == "1.0.0"
    assert candidate.validation_report.is_valid is True
    
    # Assert benchmark runs
    assert "api_latency_ms_p99" in candidate.benchmark_result.metrics
    
    # Assert GA approved
    assert candidate.approved_for_ga is True

def test_blocked_release():
    manager = ReleaseManager()
    
    # Manually sabotage a subsystem to mock a failure during the validation checks
    manager.validator.subsystems["Knowledge Graph"] = "FAIL"
    
    with pytest.raises(ReleaseBlocked):
        manager.cut_release("1.0.0")
