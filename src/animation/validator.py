from .models import ProjectTimeline
import logging

logger = logging.getLogger(__name__)

class TimelineValidator:
    @staticmethod
    def validate(project: ProjectTimeline) -> bool:
        if project.total_duration_ms <= 0:
            logger.error("Project timeline duration must be positive.")
            return False
            
        for scene in project.scenes:
            if scene.end_time_ms <= scene.start_time_ms:
                logger.error(f"Scene {scene.scene_id} has invalid duration.")
                return False
                
            for track in scene.tracks:
                # Ensure keyframes are strictly chronological
                last_time = -1
                for kf in track.keyframes:
                    if kf.timestamp_ms < last_time:
                        logger.error(f"Track {track.layer_name} in Scene {scene.scene_id} has out-of-order keyframes.")
                        return False
                    last_time = kf.timestamp_ms
                    
        return True
