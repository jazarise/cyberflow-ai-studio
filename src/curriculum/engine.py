import os
import logging
from typing import Optional
from .validator import CurriculumValidator
from .progress import ProgressTracker
from .planner import LearningPlanner
from .models import LessonNode

logger = logging.getLogger(__name__)

class CurriculumEngine:
    def __init__(self, data_dir: str = "data/curricula"):
        self.data_dir = data_dir
        self.graph = CurriculumValidator.load_and_validate(self.data_dir)
        self.planner = LearningPlanner(self.graph)
        logger.info(f"CurriculumEngine loaded {len(self.graph.nodes)} lessons.")

    def get_next_lesson(self) -> Optional[LessonNode]:
        completed = ProgressTracker.get_completed_lessons()
        next_lesson = self.planner.plan_next_lesson(completed)
        if next_lesson:
            logger.info(f"Planned next lesson: {next_lesson.lesson_id} ({next_lesson.title})")
        else:
            logger.warning("No eligible lessons found. Curriculum may be complete.")
        return next_lesson
