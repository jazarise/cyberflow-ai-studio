from src.ai.schemas import StoryboardContent
from .models import RenderTimeline
from .scene import SceneBuilder
from .synchronizer import Synchronizer

class TimelineGenerator:
    @staticmethod
    def generate(storyboard: StoryboardContent) -> RenderTimeline:
        timeline = RenderTimeline(video_duration_ms=0)
        
        current_time = 0
        for idx, scene_ai in enumerate(storyboard.scenes):
            render_scene = SceneBuilder.build(scene_ai, idx + 1, current_time)
            timeline.scenes.append(render_scene)
            current_time = render_scene.end_time_ms
            
        Synchronizer.synchronize(timeline)
        return timeline
