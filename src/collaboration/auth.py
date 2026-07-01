import logging
from typing import Optional
from .models import User, Role

logger = logging.getLogger(__name__)

class AuthManager:
    """Mock authentication manager for MVP."""
    
    def __init__(self):
        # Hardcoded users for testing
        self._users = {
            "admin_jaish": User(id="u1", username="jaish", roles={"RedTeamJourney": Role.OWNER}),
            "reviewer_bob": User(id="u2", username="bob", roles={"RedTeamJourney": Role.REVIEWER}),
            "viewer_alice": User(id="u3", username="alice", roles={"RedTeamJourney": Role.VIEWER})
        }
        
    def get_user_context(self, token: str) -> Optional[User]:
        """In a real app, this verifies a JWT or session token."""
        return self._users.get(token)
