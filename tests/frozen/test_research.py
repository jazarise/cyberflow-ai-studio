import pytest
import os
from datetime import datetime
from src.research.models import ResearchSource, TrendSignal, EmergingTopic, Recommendation
from src.research.config import ResearchConfig
from src.research.collector import CollectorEngine
from src.research.analyzer import TrendAnalyzer
from src.research.mapper import CurriculumMapper
from src.research.validator import RecommendationValidator
from src.research.recommendations import RecommendationEngine
from src.research.reports import ReportGenerator
from src.research.scheduler import ResearchScheduler

def test_collector():
    sources = [
        ResearchSource(name="Test", url="http://test.com", type="rss", domain="test_domain")
    ]
    engine = CollectorEngine()
    signals = engine.gather_all_signals(sources)
    assert len(signals) == 2
    assert "QUIC" in signals[0].title

def test_analyzer():
    signals = [
        TrendSignal(title="Introduction to QUIC", summary="QUIC is cool", link="", source_name="Test", domain="net")
    ]
    analyzer = TrendAnalyzer()
    topics = analyzer.analyze_signals(signals)
    assert len(topics) == 1
    assert topics[0].topic_name == "QUIC and HTTP/3"

def test_mapper():
    topic = EmergingTopic(topic_name="QUIC and HTTP/3", description="desc", signals=[], confidence_score=0.9, domain="net")
    mapper = CurriculumMapper()
    mapping = mapper.map_topic_to_curriculum(topic)
    assert mapping["is_new"] is True
    assert "tcp_basics" in mapping["suggested_prerequisites"]

def test_validator():
    validator = RecommendationValidator()
    
    # Should block TCP
    topic1 = EmergingTopic(topic_name="TCP Basics", description="", signals=[], confidence_score=0.9, domain="net")
    rec1 = Recommendation(suggested_title="TCP", reason="", topic=topic1)
    assert validator.validate(rec1) is False
    
    # Should allow QUIC
    topic2 = EmergingTopic(topic_name="QUIC Protocol", description="", signals=[], confidence_score=0.9, domain="net")
    rec2 = Recommendation(suggested_title="QUIC", reason="", topic=topic2)
    assert validator.validate(rec2) is True

def test_recommendation_engine():
    topic = EmergingTopic(topic_name="QUIC and HTTP/3", description="", signals=[], confidence_score=0.9, domain="net")
    
    mapper = CurriculumMapper()
    validator = RecommendationValidator()
    engine = RecommendationEngine(mapper, validator)
    
    recs = engine.generate_recommendations([topic])
    assert len(recs) == 1
    assert "QUIC" in recs[0].suggested_title

def test_scheduler():
    # Never run -> should run
    assert ResearchScheduler.should_run(None) is True
    
    # Ran yesterday -> should not run (interval is 168 hours)
    yesterday = datetime.now()
    from datetime import timedelta
    assert ResearchScheduler.should_run(datetime.now() - timedelta(days=1)) is False
    
    # Ran 8 days ago -> should run
    assert ResearchScheduler.should_run(datetime.now() - timedelta(days=8)) is True
