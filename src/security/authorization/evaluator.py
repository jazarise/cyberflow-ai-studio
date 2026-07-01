import logging
from typing import Dict, Any
from ..models import User, SecurityPolicy
from ..events import security_events, SecurityEvent, SecurityEventType

logger = logging.getLogger(__name__)

class PolicyEvaluator:
    def __init__(self):
        # Mocking some policies
        self.policies = {
            "edit_workflow": SecurityPolicy(
                policy_id="edit_workflow",
                description="Allows editing a specific workflow",
                roles_allowed=["Admin", "Editor"],
                abac_rules={"resource_owner": "{user.user_id}"}
            )
        }

    def evaluate(self, user: User, action: str, resource_attributes: Dict[str, Any]) -> bool:
        """Evaluates RBAC and ABAC to return Allow/Deny."""
        policy = self.policies.get(action)
        if not policy:
            logger.warning(f"No policy found for action: {action}")
            return False

        # 1. RBAC Check
        if user.role not in policy.roles_allowed:
            self._log_denial(user, action, "RBAC role denied")
            return False

        # 2. ABAC Check
        for rule_key, expected_val_template in policy.abac_rules.items():
            expected_val = expected_val_template.format(user=user)
            actual_val = resource_attributes.get(rule_key)
            
            if expected_val != actual_val:
                self._log_denial(user, action, f"ABAC rule failed for {rule_key}")
                return False

        security_events.emit(SecurityEvent(
            event_type=SecurityEventType.ACCESS_GRANTED,
            user_id=user.user_id,
            payload={"action": action}
        ))
        return True

    def _log_denial(self, user: User, action: str, reason: str):
        logger.warning(f"Access denied for {user.user_id} on {action}: {reason}")
        security_events.emit(SecurityEvent(
            event_type=SecurityEventType.PERMISSION_DENIED,
            user_id=user.user_id,
            payload={"action": action, "reason": reason}
        ))
