import logging
from src.workflow.events import Event, EventType, event_bus
from src.workflow.jobs import JobRepository
from src.workflow.models import WorkflowState
from .audit import AuditLogger

logger = logging.getLogger(__name__)
repo = JobRepository()

class CallbackHandler:
    @staticmethod
    def handle_callback(action: str, job_id: str, user_id: int, username: str) -> str:
        """
        Processes a callback action. Returns a string message to display to the user.
        """
        job = repo.get_job(job_id)
        if not job:
            return "Job not found."
            
        if job.state not in (WorkflowState.WAITING_REVIEW, WorkflowState.REJECTED):
            return f"Job is currently in state '{job.state.value}'. Action ignored."
            
        AuditLogger.log_action(user_id, username, action, job_id)
        
        if action == "approve":
            event_bus.emit(Event(event_type=EventType.REVIEW_APPROVED, job_id=job_id))
            return "Job approved! Publishing will begin shortly."
            
        elif action == "reject":
            # Just move to rejected state, doesn't regenerate automatically
            repo.update_job_state(job_id, WorkflowState.REJECTED)
            return "Job rejected. Awaiting further instructions."
            
        elif action == "regenerate":
            event_bus.emit(Event(event_type=EventType.REGENERATE_REQUESTED, job_id=job_id))
            return "Regeneration requested. Starting from script generation."
            
        elif action == "rerender":
            # For testing the render flow again
            repo.update_job_state(job_id, WorkflowState.VISUAL_PLANNING)
            event_bus.emit(Event(event_type=EventType.VISUAL_PLAN_READY, job_id=job_id))
            return "Re-render requested."
            
        elif action == "cancel":
            repo.update_job_state(job_id, WorkflowState.FAILED)
            return "Job cancelled."
            
        return "Unknown action."
