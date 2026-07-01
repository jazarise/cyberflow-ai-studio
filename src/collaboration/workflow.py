import logging
from .models import ContentState, User
from .permissions import PermissionEngine

logger = logging.getLogger(__name__)

class WorkflowEngine:
    """Manages the strict state machine for content."""
    
    VALID_TRANSITIONS = {
        ContentState.DRAFT: [ContentState.AI_GENERATED, ContentState.UNDER_REVIEW],
        ContentState.AI_GENERATED: [ContentState.UNDER_REVIEW],
        ContentState.UNDER_REVIEW: [ContentState.APPROVED, ContentState.CHANGES_REQUESTED],
        ContentState.CHANGES_REQUESTED: [ContentState.UNDER_REVIEW],
        ContentState.APPROVED: [ContentState.SCHEDULED, ContentState.PUBLISHED],
        ContentState.SCHEDULED: [ContentState.PUBLISHED],
        ContentState.PUBLISHED: []
    }
    
    def __init__(self, audit_logger):
        self.audit = audit_logger
        
    def transition(self, user: User, workspace_id: str, job_id: str, current_state: ContentState, target_state: ContentState) -> bool:
        # Check structural validity
        if target_state not in self.VALID_TRANSITIONS.get(current_state, []):
            logger.warning(f"Invalid transition from {current_state} to {target_state}")
            return False
            
        # Check permissions
        if not PermissionEngine.can_transition_state(user, workspace_id, current_state, target_state):
            logger.warning(f"User {user.username} lacks permission for transition")
            return False
            
        # Success
        logger.info(f"Transitioning {job_id} to {target_state}")
        self.audit.log(
            workspace_id=workspace_id,
            user_id=user.id,
            action="STATE_TRANSITION",
            target_id=job_id,
            previous_state=current_state.value,
            new_state=target_state.value
        )
        return True
