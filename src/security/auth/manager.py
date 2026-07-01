import uuid
import logging
from typing import Optional
from .jwt import JWTManager
from .mfa import MFAManager
from ..models import User, AuthToken, TokenType
from ..events import security_events, SecurityEvent, SecurityEventType

logger = logging.getLogger(__name__)

class AuthManager:
    def __init__(self):
        self.jwt_manager = JWTManager()
        self.mfa_manager = MFAManager()
        
        # Mock user database
        self.users = {
            "admin": User(user_id="u_1", username="admin", role="Admin", mfa_enabled=True),
            "editor": User(user_id="u_2", username="editor", role="Editor", mfa_enabled=False)
        }
        
    def login(self, username: str, password: str) -> Optional[User]:
        """Mock login verifying username and password."""
        # For MVP, password is 'password123'
        if password != "password123":
            security_events.emit(SecurityEvent(
                event_type=SecurityEventType.LOGIN_FAILED,
                payload={"username": username, "reason": "Invalid credentials"}
            ))
            logger.warning(f"Login failed for {username}")
            return None
            
        user = self.users.get(username)
        if not user:
            return None
            
        security_events.emit(SecurityEvent(
            event_type=SecurityEventType.USER_LOGIN,
            user_id=user.user_id
        ))
        logger.info(f"User {username} logged in successfully.")
        return user
        
    def issue_token(self, user: User) -> AuthToken:
        token_str = self.jwt_manager.encode(
            payload={"sub": user.user_id, "role": user.role},
            expires_in_seconds=3600
        )
        
        token = AuthToken(
            token=token_str,
            token_type=TokenType.ACCESS,
            expires_at=3600
        )
        
        security_events.emit(SecurityEvent(
            event_type=SecurityEventType.TOKEN_ISSUED,
            user_id=user.user_id
        ))
        
        return token
