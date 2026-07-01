from src.curriculum.models import Lesson
from .models import ThumbnailTemplate, BrandingConfig
from .templates import TemplateRegistry

class ThumbnailPlanner:
    def __init__(self, branding_config: BrandingConfig = None):
        self.branding = branding_config or BrandingConfig()

    def plan(self, lesson: Lesson) -> ThumbnailTemplate:
        """Selects the best template based on lesson metadata."""
        return TemplateRegistry.get_template(lesson.category, lesson.difficulty)
