from typing import List
from .events import eprph_events, EPRPHEvent, EPRPHEventType

class SecurityValidator:
    """Executes mock dependency scans and RBAC checks."""
    
    def validate_security(self, mock_vulnerabilities: List[str] = None) -> bool:
        if mock_vulnerabilities:
            eprph_events.emit(EPRPHEvent(
                event_type=EPRPHEventType.SECURITY_GATE_FAILED,
                payload={"vulnerabilities": mock_vulnerabilities}
            ))
            return False
            
        eprph_events.emit(EPRPHEvent(
            event_type=EPRPHEventType.SECURITY_CERTIFIED,
            payload={"status": "CLEAN"}
        ))
        return True
