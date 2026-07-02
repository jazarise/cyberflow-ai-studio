import pytest
from src.workflow.analytics import AnalyticsRepository, ContentAnalytics, MockYouTubeAnalytics
import asyncio

def test_mock_analytics():
    mock = MockYouTubeAnalytics()
    data = asyncio.run(mock.fetch_analytics("job-123", "vid-abc"))
    assert data.job_id == "job-123"
    assert data.youtube_video_id == "vid-abc"
    assert data.views > 0
    assert data.watch_time > 0

def test_analytics_repo(tmp_path):
    db_path = str(tmp_path / "test.db")
    repo = AnalyticsRepository(db_path=db_path)
    
    analytics = ContentAnalytics(
        job_id="job-1",
        youtube_video_id="vid-1",
        views=1000,
        ai_insights="Great video"
    )
    
    repo.save_analytics(analytics)
    
    saved = repo.get_latest_analytics("job-1")
    assert saved is not None
    assert saved.job_id == "job-1"
    assert saved.views == 1000
    assert saved.ai_insights == "Great video"
    
    empty = repo.get_latest_analytics("job-2")
    assert empty is None
