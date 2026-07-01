import logging
from src.curriculum.models import LessonNode
from .schemas import ContentPackage

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    pass

class ContentValidator:
    def validate(self, package: ContentPackage, lesson: LessonNode) -> bool:
        """
        Validates the generated content package against constraints.
        """
        if package.lesson_id != lesson.lesson_id:
            raise ValidationError(f"Package lesson ID {package.lesson_id} does not match requested {lesson.lesson_id}")
            
        if not package.script.hook:
            raise ValidationError("Script is missing a hook.")
            
        if not package.script.body:
            raise ValidationError("Script is missing the body narration.")
            
        if len(package.storyboard.scenes) == 0:
            raise ValidationError("Storyboard has no scenes.")
            
        # Check metadata
        if len(package.metadata.youtube_title) > 100:
            raise ValidationError("YouTube title is too long.")
            
        return True
