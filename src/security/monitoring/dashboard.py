from typing import Dict, Any
from ..events import security_events, SecurityEventType

class SecurityDashboard:
    def __init__(self):
        self.stats = {
            "logins_success": 0,
            "logins_failed": 0,
            "rate_limits": 0,
            "permission_denials": 0
        }
        
        # Wire up event listeners to aggregate stats
        security_events.subscribe(SecurityEventType.USER_LOGIN, self._on_login)
        security_events.subscribe(SecurityEventType.LOGIN_FAILED, self._on_login_fail)
        security_events.subscribe(SecurityEventType.RATE_LIMIT_EXCEEDED, self._on_rate_limit)
        security_events.subscribe(SecurityEventType.PERMISSION_DENIED, self._on_denial)

    def _on_login(self, event):
        self.stats["logins_success"] += 1

    def _on_login_fail(self, event):
        self.stats["logins_failed"] += 1

    def _on_rate_limit(self, event):
        self.stats["rate_limits"] += 1
        
    def _on_denial(self, event):
        self.stats["permission_denials"] += 1

    def get_summary(self) -> Dict[str, Any]:
        return self.stats.copy()
