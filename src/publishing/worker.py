import logging
import time
from .models import Platform
from .queue import JobQueue
from .metadata import MetadataEngine
from .youtube import YouTubePublisher
from .instagram import InstagramPublisher

logger = logging.getLogger(__name__)

class PublishingWorker:
    def __init__(self, queue: JobQueue):
        self.queue = queue
        self.publishers = {
            Platform.YOUTUBE: YouTubePublisher(),
            Platform.INSTAGRAM: InstagramPublisher()
        }

    def process_next_job(self) -> bool:
        """Pops one job and processes it. Returns True if a job was processed."""
        job = self.queue.get_pending_job()
        if not job:
            return False
            
        logger.info(f"Worker picked up job {job.job_id} for platform {job.platform.value}")
        
        try:
            publisher = self.publishers[job.platform]
            if not publisher.validate(job):
                raise ValueError("Validation failed")
                
            raw_meta = MetadataEngine.load_metadata(job.metadata_json_path)
            
            if job.platform == Platform.YOUTUBE:
                formatted_meta = MetadataEngine.format_for_youtube(raw_meta)
            else:
                formatted_meta = MetadataEngine.format_for_instagram(raw_meta)
                
            # Perform publish
            result_url = publisher.publish(job, formatted_meta)
            logger.info(f"Job {job.job_id} succeeded. URL: {result_url}")
            
            self.queue.mark_completed(job.job_id, success=True)
            
        except Exception as e:
            logger.error(f"Job {job.job_id} failed: {e}")
            self.queue.mark_completed(job.job_id, success=False, error=str(e))
            
        return True
        
    def run_loop(self, poll_interval_sec: int = 5):
        """Infinite worker loop. Ideal for a background thread/process."""
        logger.info("Publishing Worker started.")
        while True:
            if not self.process_next_job():
                time.sleep(poll_interval_sec)
