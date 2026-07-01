from .models import RenderTimeline
import logging

logger = logging.getLogger(__name__)

class Synchronizer:
    @staticmethod
    def synchronize(timeline: RenderTimeline):
        """
        Ensures that scenes align perfectly without gaps.
        In the future, this module will align subtitles and narration precisely.
        """
        current_time = 0
        for scene in timeline.scenes:
            if scene.start_time_ms != current_time:
                logger.warning(f"Scene {scene.scene_id} start time adjusted for synchronization.")
                scene.start_time_ms = current_time
                scene.end_time_ms = current_time + scene.duration_ms
            current_time = scene.end_time_ms
            
        timeline.video_duration_ms = current_time
