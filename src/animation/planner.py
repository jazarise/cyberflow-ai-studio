from src.ai.schemas import Scene
from .models import SceneTimeline, TimelineTrack

class AnimationPlanner:
    @staticmethod
    def plan_scene(scene: Scene, scene_index: int, duration_ms: int = 5000) -> SceneTimeline:
        """
        Takes an AI-generated Scene and infers the necessary animation tracks.
        """
        start_time = scene_index * duration_ms
        end_time = start_time + duration_ms
        
        timeline = SceneTimeline(
            scene_id=scene_index,
            start_time_ms=start_time,
            end_time_ms=end_time
        )
        
        # Example: Every scene gets a background, some visual element based on the prompt, and text
        timeline.tracks.append(TimelineTrack(layer_name="background", asset_id="bg_default"))
        timeline.tracks.append(TimelineTrack(layer_name="foreground", asset_id="generated_asset"))
        
        return timeline
