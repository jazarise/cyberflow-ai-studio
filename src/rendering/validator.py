import os
import logging
from .models import RenderJob
from .events import render_events, RenderEvent, RenderEventType

logger = logging.getLogger(__name__)

class OutputValidator:
    def validate(self, job: RenderJob) -> bool:
        if not job.output_path or not os.path.exists(job.output_path):
            logger.error(f"Validation failed: Output file missing for {job.job_id}")
            return False
            
        size = os.path.getsize(job.output_path)
        if size == 0:
            logger.error(f"Validation failed: Output file is empty for {job.job_id}")
            return False
            
        # In a real system, we'd use ffprobe to verify codec, duration, and resolution
        
        render_events.emit(RenderEvent(
            event_type=RenderEventType.RENDER_VALIDATED,
            job_id=job.job_id
        ))
        return True
