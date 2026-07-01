import pytest
from unittest.mock import patch, MagicMock
from src.publishing.metadata import MetadataGenerator
from src.publishing.manager import PublishingManager
from src.workflow.models import Job, WorkflowState
from src.workflow.jobs import JobRepository
from src.workflow.events import event_bus, EventType

def test_metadata_generator():
    job_data = {
        "script": {
            "title": "Test Lesson",
            "hook": "This is a hook.",
            "keywords": ["Docker", "Containers"]
        }
    }
    metadata = MetadataGenerator.generate(job_data)
    
    assert metadata.title == "Test Lesson"
    assert "This is a hook." in metadata.description
    assert "#Docker" in metadata.hashtags
    assert "#Containers" in metadata.hashtags
    assert "#CyberFlow" in metadata.hashtags

def test_publishing_manager_success(tmp_path):
    repo = JobRepository(db_path=str(tmp_path / "test.db"))
    job = Job(job_id="job123", lesson_id="test", state=WorkflowState.PUBLISHING, data={"video_path": "test.mp4"})
    repo.create_job(job)
    
    emitted = []
    def spy(event):
        emitted.append(event)
        
    event_bus.subscribe(EventType.YOUTUBE_UPLOAD_COMPLETED, spy)
    event_bus.subscribe(EventType.INSTAGRAM_UPLOAD_COMPLETED, spy)
    
    with patch("src.publishing.manager.YouTubePublisher") as MockYT, \
         patch("src.publishing.manager.InstagramPublisher") as MockIG, \
         patch("src.publishing.manager.JobRepository", return_value=repo), \
         patch.dict('os.environ', {'PUBLISH_DRY_RUN': 'false'}):
        
        yt_status = MagicMock()
        yt_status.success = True
        yt_status.url = "http://yt.test"
        MockYT.publish.return_value = yt_status
        
        ig_status = MagicMock()
        ig_status.success = True
        ig_status.url = "http://ig.test"
        MockIG.publish.return_value = ig_status
        
        success = PublishingManager.publish("job123")
        
    assert success is True
    assert len(emitted) == 2
    assert emitted[0].event_type == EventType.YOUTUBE_UPLOAD_COMPLETED
    assert emitted[1].event_type == EventType.INSTAGRAM_UPLOAD_COMPLETED
    
    updated_job = repo.get_job("job123")
    assert updated_job.data["youtube_url"] == "http://yt.test"
    assert updated_job.data["instagram_url"] == "http://ig.test"

def test_publishing_manager_yt_failure(tmp_path):
    repo = JobRepository(db_path=str(tmp_path / "test.db"))
    job = Job(job_id="job123", lesson_id="test", state=WorkflowState.PUBLISHING, data={"video_path": "test.mp4"})
    repo.create_job(job)
    
    with patch("src.publishing.manager.YouTubePublisher") as MockYT, \
         patch("src.publishing.manager.JobRepository", return_value=repo), \
         patch.dict('os.environ', {'PUBLISH_DRY_RUN': 'false'}):
        
        yt_status = MagicMock()
        yt_status.success = False
        yt_status.error_message = "Quota exceeded"
        MockYT.publish.return_value = yt_status
        
        success = PublishingManager.publish("job123")
        
    assert success is False
