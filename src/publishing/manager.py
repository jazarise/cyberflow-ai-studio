import logging
from src.workflow.events import Event, EventType, event_bus
from src.workflow.jobs import JobRepository
from .models import PublishStatus
from .metadata import MetadataGenerator
from .youtube import YouTubePublisher
from .instagram import InstagramPublisher
from .audit import PublishAudit

logger = logging.getLogger(__name__)

class PublishingManager:
    @staticmethod
    def publish(job_id: str) -> bool:
        repo = JobRepository()
        job = repo.get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found for publishing.")
            return False
            
        video_path = job.data.get("video_path")
        if not video_path:
            logger.error(f"Job {job_id} missing video_path.")
            return False
            
        metadata = MetadataGenerator.generate(job.data)
        
        import os
        DRY_RUN = os.getenv("PUBLISH_DRY_RUN", "true").lower() == "true"
        
        # 1. YouTube Upload
        logger.info(f"Starting YouTube upload for {job_id}. Dry Run: {DRY_RUN}")
        if DRY_RUN:
            yt_status = PublishStatus(platform="youtube", success=True, url="https://youtube.com/watch?v=mock_video")
        else:
            yt_status = YouTubePublisher.publish(video_path, metadata)
        PublishAudit.log_publish(job_id, yt_status)
        
        if yt_status.success:
            event_bus.emit(Event(event_type=EventType.YOUTUBE_UPLOAD_COMPLETED, job_id=job_id, payload={"url": yt_status.url}))
        else:
            logger.error(f"YouTube upload failed: {yt_status.error_message}")
            return False
            
        # 2. Instagram Upload (requires public URL, we pass mock path for MVP)
        logger.info(f"Starting Instagram upload for {job_id}. Dry Run: {DRY_RUN}")
        if DRY_RUN:
            ig_status = PublishStatus(platform="instagram", success=True, url="https://instagram.com/p/mock_post")
        else:
            ig_status = InstagramPublisher.publish(yt_status.url or video_path, metadata)
        PublishAudit.log_publish(job_id, ig_status)
        
        if ig_status.success:
            event_bus.emit(Event(event_type=EventType.INSTAGRAM_UPLOAD_COMPLETED, job_id=job_id, payload={"url": ig_status.url}))
        else:
            logger.error(f"Instagram upload failed: {ig_status.error_message}")
            return False
            
        # If all successful
        # Update job data with URLs
        job_data = job.data
        job_data["youtube_url"] = yt_status.url
        job_data["instagram_url"] = ig_status.url
        repo.update_job_state(job_id, job.state, job_data)
        
        return True
