import pytest
import uuid
from src.experiments.statistics import StatisticalEngine
from src.experiments.analyzer import ExperimentAnalyzer
from src.experiments.models import ExperimentRecord, ExperimentConfig, Variant

def test_statistical_engine():
    engine = StatisticalEngine()
    
    # Base control (5% CTR)
    ctrl_samples = 10000
    ctrl_conversions = 500
    
    # Variant A: slightly better but not significant (5.2%)
    varA_samples = 10000
    varA_conversions = 520
    
    confA = engine.calculate_confidence(ctrl_conversions, ctrl_samples, varA_conversions, varA_samples)
    assert confA < 95.0
    
    # Variant B: significantly better (6.5%)
    varB_samples = 10000
    varB_conversions = 650
    
    confB = engine.calculate_confidence(ctrl_conversions, ctrl_samples, varB_conversions, varB_samples)
    assert confB > 99.0
    
    uplift = engine.calculate_uplift(500/10000, 650/10000)
    assert uplift == 30.0

def test_experiment_analyzer_significant_winner():
    config = ExperimentConfig(
        experiment_id=str(uuid.uuid4()),
        job_id="test_job",
        experiment_type="Title",
        objective="ctr",
        success_metric="ctr",
        confidence_threshold=95.0,
        minimum_samples=1000
    )
    
    record = ExperimentRecord(
        experiment_id=config.experiment_id,
        config=config,
        variants=[
            Variant(variant_id="V1", content="Control"),
            Variant(variant_id="V2", content="Variant")
        ]
    )
    
    analyzer = ExperimentAnalyzer()
    
    # Simulate V2 being a clear winner
    simulated_metrics = [
        {"samples": 2000, "conversions": 100}, # 5%
        {"samples": 2000, "conversions": 150}  # 7.5%
    ]
    
    result = analyzer.analyze(record, simulated_metrics)
    assert result.is_significant is True
    assert result.winner_variant_id == "V2"

def test_experiment_analyzer_insufficient_samples():
    config = ExperimentConfig(
        experiment_id=str(uuid.uuid4()),
        job_id="test_job",
        experiment_type="Title",
        objective="ctr",
        success_metric="ctr",
        confidence_threshold=95.0,
        minimum_samples=10000 # very high requirement
    )
    
    record = ExperimentRecord(
        experiment_id=config.experiment_id,
        config=config,
        variants=[
            Variant(variant_id="V1", content="Control"),
            Variant(variant_id="V2", content="Variant")
        ]
    )
    
    analyzer = ExperimentAnalyzer()
    
    # Small sample sizes
    simulated_metrics = [
        {"samples": 2000, "conversions": 100}, # 5%
        {"samples": 2000, "conversions": 150}  # 7.5%
    ]
    
    result = analyzer.analyze(record, simulated_metrics)
    assert result.is_significant is False
    assert result.winner_variant_id is None
    assert "Insufficient samples" in result.summary
