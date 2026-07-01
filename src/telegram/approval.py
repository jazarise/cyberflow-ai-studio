import logging
from .models import JobState
from .state import state_manager

logger = logging.getLogger(__name__)

class ApprovalWorkflow:
    @staticmethod
    def approve(lesson_id: str):
        logger.info(f"User approved lesson {lesson_id}")
        state_manager.update_state(lesson_id, JobState.APPROVED)
        # TODO: Trigger Publishing Engine
        
    @staticmethod
    def reject(lesson_id: str):
        logger.info(f"User rejected lesson {lesson_id}")
        state_manager.update_state(lesson_id, JobState.REJECTED)
        
    @staticmethod
    def regenerate(lesson_id: str, scope: str = "all"):
        logger.info(f"User requested regeneration for {lesson_id}, scope: {scope}")
        state_manager.update_state(lesson_id, JobState.GENERATING)
        # TODO: Trigger Content Pipeline again
