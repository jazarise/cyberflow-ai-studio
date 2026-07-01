import logging
from typing import List
from .models import Platform
from .queue import JobQueue
from .history import PublishingHistory

logger = logging.getLogger(__name__)

class PublishingEngine:
    def __init__(self):
        self.queue = JobQueue()
        self.history = PublishingHistory()

    def submit_approved_content(self, lesson_id: str, video_path: str, thumbnail_path: str, metadata_path: str, platforms: List[Platform] = None):
        """
        Takes approved assets and enqueues them for publishing across requested platforms.
        """
        if not platforms:
            platforms = [Platform.YOUTUBE, Platform.INSTAGRAM]
            
        logger.info(f"Submitting lesson {lesson_id} to {len(platforms)} platforms.")
        
        job_ids = []
        for platform in platforms:
            jid = self.queue.enqueue(lesson_id, platform, video_path, thumbnail_path, metadata_path)
            job_ids.append(jid)
            
        return job_ids

    def get_lesson_history(self, lesson_id: str):
        return self.history.get_history(lesson_id)
