import logging
from .models import User, Role
from .permissions import PermissionEngine

logger = logging.getLogger(__name__)

class CollaborationValidator:
    @staticmethod
    def can_be_assigned_task(user: User, workspace_id: str) -> bool:
        role = PermissionEngine.get_role(user, workspace_id)
        # Viewers cannot be assigned tasks
        return role != Role.VIEWER
