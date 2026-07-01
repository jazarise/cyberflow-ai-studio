from typing import List
from src.ai.schemas import StoryboardContent
from .models import ProjectTimeline
from .planner import AnimationPlanner
from .effects import EffectRegistry
from .keyframes import KeyframeGenerator

class TimelineBuilder:
    def __init__(self, registry: EffectRegistry, scene_duration_ms: int = 5000):
        self.registry = registry
        self.scene_duration_ms = scene_duration_ms

    def build(self, storyboard: StoryboardContent) -> ProjectTimeline:
        total_duration = len(storyboard.scenes) * self.scene_duration_ms
        project = ProjectTimeline(total_duration_ms=total_duration)
        
        for idx, scene in enumerate(storyboard.scenes):
            scene_timeline = AnimationPlanner.plan_scene(scene, idx, self.scene_duration_ms)
            
            # Apply some default effects for demonstration
            # In a real scenario, the Planner would assign specific effect IDs based on the scene's content
            try:
                fade_in = self.registry.get_effect("fade_in")
                for track in scene_timeline.tracks:
                    frames = KeyframeGenerator.generate(scene_timeline.start_time_ms, fade_in)
                    track.keyframes.extend(frames)
            except KeyError:
                pass
                
            project.scenes.append(scene_timeline)
            
        return project
