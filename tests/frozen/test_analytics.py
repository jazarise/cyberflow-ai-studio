import pytest
from datetime import datetime
from src.analytics.models import VideoAnalytics, PlatformMetrics
from src.analytics.trends import TrendAnalyzer
from src.analytics.scoring import ScoringEngine
from src.analytics.insights import InsightEngine
from src.analytics.recommendations import RecommendationEngine

@pytest.fixture
def sample_videos():
    v1 = VideoAnalytics(
        lesson_id="1", title="A", domain="linux", duration_seconds=30, tags=["#linux", "#basics"], 
        published_date=datetime.utcnow()
    )
    v1.metrics["youtube"] = PlatformMetrics(platform_name="youtube", views=100, retention_percentage=50.0)
    
    v2 = VideoAnalytics(
        lesson_id="2", title="B", domain="networking", duration_seconds=60, tags=["#networking", "#tcp"], 
        published_date=datetime.utcnow()
    )
    v2.metrics["youtube"] = PlatformMetrics(platform_name="youtube", views=1000, retention_percentage=80.0) # Viral
    
    v3 = VideoAnalytics(
        lesson_id="3", title="C", domain="linux", duration_seconds=35, tags=["#linux", "#bash"], 
        published_date=datetime.utcnow()
    )
    v3.metrics["youtube"] = PlatformMetrics(platform_name="youtube", views=120, retention_percentage=55.0)
    
    return [v1, v2, v3]

def test_trend_analyzer(sample_videos):
    baselines = TrendAnalyzer.calculate_rolling_averages(sample_videos, window_size=30)
    # Median of [100, 120, 1000] is 120
    assert baselines["views"] == 120
    # Median of [50, 55, 80] is 55
    assert baselines["retention"] == 55.0

def test_scoring_and_insights(sample_videos):
    baselines = {"views": 120, "retention": 55.0}
    scored = ScoringEngine.score_videos(sample_videos, baselines)
    
    # v2 should be top performer (1000 / 120 > 1.2)
    assert scored[0]["video"].lesson_id == "2"
    assert scored[0]["score"] > 8.0
    
    insights = InsightEngine.extract_insights(scored)
    assert insights["top_domain"] == "networking"
    assert "#networking" in insights["top_tags"]

def test_recommendation_engine():
    insights = {"avg_duration": 35, "top_tags": ["#linux"], "top_domain": "linux"}
    feedback = RecommendationEngine.generate_feedback(insights)
    
    # Should recommend short scripts and linux tags
    assert any("shorter" in f.instruction.lower() for f in feedback)
    assert any("linux" in f.instruction.lower() for f in feedback)
