from typing import Optional
from .models import IdentityContext

class GovernanceLayer:
    """Enforces authentication and authorization."""
    
    def authenticate(self, token: str) -> Optional[IdentityContext]:
        if token == "valid-admin-token":
            return IdentityContext(user_id="admin1", tenant_id="global", roles=["admin"], is_authenticated=True)
        if token == "valid-user-token":
            return IdentityContext(user_id="user1", tenant_id="tenant-1", roles=["user"], is_authenticated=True)
        return None
        
    def authorize(self, identity: IdentityContext, path: str) -> bool:
        if path.startswith("/api/v1/admin") and "admin" not in identity.roles:
            return False
        return True
