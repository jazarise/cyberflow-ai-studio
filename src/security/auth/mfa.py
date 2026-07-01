import logging
from ..models import User
from ..events import security_events, SecurityEvent, SecurityEventType

logger = logging.getLogger(__name__)

class MFAManager:
    def __init__(self):
        pass

    def requires_mfa(self, user: User) -> bool:
        if user.role == "Admin":
            return True
        return user.mfa_enabled

    def verify_totp(self, user: User, code: str) -> bool:
        """Mock verification of a TOTP code."""
        # For the MVP, we accept '123456' as a valid mock code for testing
        is_valid = (code == "123456")
        
        if is_valid:
            security_events.emit(SecurityEvent(
                event_type=SecurityEventType.MFA_VERIFIED,
                user_id=user.user_id
            ))
            logger.info(f"MFA verified for user {user.user_id}")
        else:
            logger.warning(f"MFA failed for user {user.user_id}")
            
        return is_valid
