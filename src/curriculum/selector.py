from typing import Optional, Tuple
from .models import Curriculum, Lesson, LessonStatus
from .progress import ProgressManager

class LessonSelector:
    def __init__(self, progress_manager: ProgressManager):
        self.progress_manager = progress_manager

    def get_next_lesson(self, curriculum: Curriculum) -> Optional[Lesson]:
        """
        Returns the first pending lesson in the curriculum.
        Skips published, processing, and failed lessons (unless explicitly retried).
        """
        for lesson in curriculum.lessons:
            state = self.progress_manager.get_state(curriculum.series, lesson.id)
            if state.status == LessonStatus.PENDING:
                return lesson
        return None
