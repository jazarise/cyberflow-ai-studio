import pytest
import os
from src.learning.engine import LearningEngine
from src.learning.prompt_learning import PromptOptimizer
from src.learning.models import LearningRecommendation, OptimizationRule, OptimizationCategory
from src.learning.reports import ReportGenerator

def test_recommendation_generation():
    engine = LearningEngine()
    recs = engine.generate_recommendations([{}]) # mock data
    assert len(recs) == 2 # Prompt + Visual
    
    assert recs[0].rule.category == OptimizationCategory.PROMPT
    assert recs[0].rule.config_key == "hook_duration_seconds"
    assert recs[0].rule.suggested_value == 5

def test_versioning_and_rollback(tmp_path):
    engine = LearningEngine()
    # Mock history dir
    engine.versioning.history_dir = str(tmp_path)
    
    recs = engine.generate_recommendations([{}])
    version = engine.approve_recommendations(recs)
    
    assert version.version == "1.1"
    assert len(engine.rule_engine.active_rules) == 2
    
    # Test getting config
    assert engine.rule_engine.get_config_override("prompt", "hook_duration_seconds") == 5
    
    # Test rollback
    old_version = engine.versioning.rollback("1.1")
    assert old_version is not None
    assert len(old_version.rules) == 2

def test_scorecard(tmp_path):
    engine = LearningEngine()
    engine.versioning.history_dir = str(tmp_path)
    recs = engine.generate_recommendations([{}])
    version = engine.approve_recommendations(recs)
    
    scorecard = ReportGenerator.generate_scorecard(version, {})
    assert scorecard.version == "1.1"
    assert len(scorecard.changes) == 2
    
    filepath = str(tmp_path / "scorecard.md")
    ReportGenerator.export_scorecard_md(scorecard, filepath)
    
    assert os.path.exists(filepath)
    with open(filepath, "r") as f:
        content = f.read()
        assert "Optimization History" in content
        assert "+18% average watch time" in content
