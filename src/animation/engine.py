import logging
from src.ai.schemas import StoryboardContent
from .models import ProjectTimeline
from .effects import EffectRegistry
from .timeline import TimelineBuilder
from .transitions import TransitionsEngine
from .validator import TimelineValidator

logger = logging.getLogger(__name__)

class AnimationEngine:
    def __init__(self, assets_dir: str = "assets/animations"):
        self.registry = EffectRegistry(assets_dir)
        self.timeline_builder = TimelineBuilder(self.registry)
        self.transitions = TransitionsEngine(self.registry)
        self.validator = TimelineValidator()

    def generate_timeline(self, storyboard: StoryboardContent) -> ProjectTimeline:
        """Converts a Storyboard into a fully keyed animation timeline."""
        logger.info("Generating animation timeline from storyboard.")
        
        project = self.timeline_builder.build(storyboard)
        
        # Apply transitions between consecutive scenes
        for i in range(len(project.scenes) - 1):
            self.transitions.apply_transition(project.scenes[i], project.scenes[i+1])
            
        # Sort keyframes for all tracks
        for scene in project.scenes:
            for track in scene.tracks:
                track.keyframes.sort(key=lambda kf: kf.timestamp_ms)
                
        if not self.validator.validate(project):
            raise ValueError("Timeline validation failed.")
            
        logger.info(f"Timeline generation complete. Total scenes: {len(project.scenes)}, Duration: {project.total_duration_ms}ms")
        return project
