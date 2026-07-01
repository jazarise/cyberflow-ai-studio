import logging
from .models import User, Role, ContentState

logger = logging.getLogger(__name__)

class PermissionEngine:
    """Evaluates whether a user can perform specific actions in a workspace."""
    
    @staticmethod
    def get_role(user: User, workspace_id: str) -> Role:
        return user.roles.get(workspace_id, Role.VIEWER)
        
    @staticmethod
    def can_transition_state(user: User, workspace_id: str, current_state: ContentState, target_state: ContentState) -> bool:
        role = PermissionEngine.get_role(user, workspace_id)
        
        if role in [Role.OWNER, Role.ADMIN]:
            return True
            
        if role == Role.REVIEWER:
            # Reviewers can approve or request changes from UNDER_REVIEW
            if current_state == ContentState.UNDER_REVIEW and target_state in [ContentState.APPROVED, ContentState.CHANGES_REQUESTED]:
                return True
            return False
            
        if role == Role.EDITOR:
            # Editors can move drafts to review
            if current_state in [ContentState.DRAFT, ContentState.AI_GENERATED, ContentState.CHANGES_REQUESTED] and target_state == ContentState.UNDER_REVIEW:
                return True
            return False
            
        return False
        
    @staticmethod
    def can_publish(user: User, workspace_id: str) -> bool:
        role = PermissionEngine.get_role(user, workspace_id)
        return role in [Role.OWNER, Role.ADMIN]
