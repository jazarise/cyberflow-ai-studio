from .models import RenderTimeline
import logging

logger = logging.getLogger(__name__)

class TimelineValidator:
    @staticmethod
    def validate(timeline: RenderTimeline) -> bool:
        if not timeline.scenes:
            logger.error("Timeline has no scenes.")
            return False
            
        current_time = 0
        for scene in timeline.scenes:
            if scene.start_time_ms != current_time:
                logger.error(f"Scene {scene.scene_id} has overlapping or gapped timing. Expected {current_time}, got {scene.start_time_ms}")
                return False
                
            if scene.duration_ms <= 0:
                logger.error(f"Scene {scene.scene_id} has invalid duration: {scene.duration_ms}")
                return False
                
            current_time = scene.end_time_ms
            
        if timeline.video_duration_ms != current_time:
            logger.error(f"Timeline total duration mismatch. Expected {current_time}, got {timeline.video_duration_ms}")
            return False
            
        return True
