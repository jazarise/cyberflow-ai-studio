import logging
from typing import List
from .models import PlannedLesson, CalendarConfig
from .calendar import CalendarEngine
from .scheduler import Scheduler
from .batch import BatchGenerator
from .backlog import BacklogManager
from .validator import PlannerValidator
from .optimizer import Optimizer
from src.curriculum.engine import CurriculumEngine

logger = logging.getLogger(__name__)

class ContentPlannerEngine:
    def __init__(self, target_backlog: int = 14):
        self.target_backlog = target_backlog
        self.curriculum = CurriculumEngine()
        self.calendar = CalendarEngine(CalendarConfig(strict_mapping=False))
        self.scheduler = Scheduler(self.calendar)
        self.batch_gen = BatchGenerator(self.curriculum, self.scheduler)
        
    def maintain_backlog(self) -> List[PlannedLesson]:
        """Checks backlog size and generates enough lessons to hit the target."""
        current_size = BacklogManager.get_current_backlog_size()
        deficit = self.target_backlog - current_size
        
        if deficit <= 0:
            logger.info(f"Backlog is healthy ({current_size}/{self.target_backlog}). No planning needed.")
            return []
            
        logger.info(f"Backlog deficit detected. Planning {deficit} new lessons.")
        
        start_date = BacklogManager.get_latest_scheduled_date()
        plan = self.batch_gen.generate_batch(deficit, start_date)
        
        plan = Optimizer.optimize(plan)
        
        if not PlannerValidator.validate_plan(plan):
            logger.error("Generated plan failed validation! Check for duplicates or date collisions.")
            return []
            
        # Here we would insert `plan` into the `jobs` database table so the Workflow Orchestrator can pick it up.
        logger.info(f"Successfully planned {len(plan)} lessons.")
        return plan
