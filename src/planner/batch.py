from typing import List
import logging
from src.curriculum.engine import CurriculumEngine
from .models import PlannedLesson
from .scheduler import Scheduler
from .calendar import CalendarEngine
from .backlog import BacklogManager
from .validator import PlannerValidator
from .optimizer import Optimizer

logger = logging.getLogger(__name__)

class BatchGenerator:
    def __init__(self, curriculum: CurriculumEngine, scheduler: Scheduler):
        self.curriculum = curriculum
        self.scheduler = scheduler

    def generate_batch(self, count: int, start_date: str) -> List[PlannedLesson]:
        from datetime import date
        current_date = date.fromisoformat(start_date) if isinstance(start_date, str) else start_date
        
        planned = []
        for _ in range(count):
            next_lesson = self.curriculum.get_next_lesson()
            if not next_lesson:
                logger.warning("Curriculum exhausted. Cannot complete full batch.")
                break
                
            scheduled = self.scheduler.schedule_lesson(next_lesson, current_date)
            planned.append(scheduled)
            
            # Update state for next iteration
            current_date = scheduled.planned_publish_date
            # The CurriculumEngine planner relies on completed IDs, but to plan a batch 
            # we must pretend the lessons we just planned are "completed" for prerequisite checks of the NEXT item in the batch.
            # We inject this into the progress tracker state temporarily.
            self.curriculum.planner.graph.nodes[next_lesson.lesson_id] # just accessing
            # HACK: Mock completion so prereqs unlock within the same batch
            if not hasattr(self, '_mock_completed'):
                self._mock_completed = set()
            self._mock_completed.add(next_lesson.lesson_id)
            
            # Let's monkeypatch the planner's completed list for this batch context
            def get_eligible_override(completed_ids):
                return self.curriculum.planner.__class__.get_eligible_nodes(
                    self.curriculum.planner, 
                    completed_ids.union(self._mock_completed)
                )
            self.curriculum.planner.get_eligible_nodes = get_eligible_override
            
        return planned
