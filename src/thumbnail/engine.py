import logging
from src.curriculum.models import Lesson
from .models import BrandingConfig
from .planner import ThumbnailPlanner
from .branding import BrandingEngine
from .exporter import ThumbnailExporter
from .validator import ThumbnailValidator

logger = logging.getLogger(__name__)

class ThumbnailEngine:
    def __init__(self, output_dir: str, branding_config: BrandingConfig = None):
        self.output_dir = output_dir
        self.branding_config = branding_config or BrandingConfig()
        self.planner = ThumbnailPlanner(self.branding_config)
        self.branding_engine = BrandingEngine(self.branding_config)
        self.validator = ThumbnailValidator()

    def generate_thumbnail(self, lesson: Lesson) -> str:
        """
        Plans, brands, lays out, exports, and validates a thumbnail for the given lesson.
        """
        logger.info(f"Generating thumbnail for Lesson {lesson.id}: {lesson.title}")
        
        template = self.planner.plan(lesson)
        logger.info(f"Selected template: {template.name}")
        
        img = self.branding_engine.apply_branding(template, lesson.title)
        
        filepath = ThumbnailExporter.export(img, self.output_dir, lesson.id)
        
        if not self.validator.validate(filepath):
            raise RuntimeError(f"Thumbnail validation failed for {filepath}")
            
        logger.info(f"Thumbnail exported successfully to {filepath}")
        return filepath
