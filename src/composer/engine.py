import logging
from src.ai.schemas import StoryboardContent
from .timeline import TimelineGenerator
from .validator import TimelineValidator
from .exporter import TimelineExporter
from .layers import LayerManager

logger = logging.getLogger(__name__)

class ComposerEngine:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.validator = TimelineValidator()

    def compile_timeline(self, storyboard: StoryboardContent) -> str:
        """
        Consumes the AI Storyboard and orchestrates a validated RenderTimeline JSON.
        """
        logger.info("Compiling scene timeline from storyboard...")
        
        timeline = TimelineGenerator.generate(storyboard)
        
        # Sort layers to ensure predictable Z-index rendering
        for scene in timeline.scenes:
            scene.elements = LayerManager.sort_elements(scene.elements)
            
        if not self.validator.validate(timeline):
            raise ValueError("Scene composition validation failed.")
            
        filepath = TimelineExporter.export(timeline, self.output_dir)
        logger.info(f"Timeline exported successfully to {filepath}")
        
        return filepath
