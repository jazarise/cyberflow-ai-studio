from typing import Optional, List
from .models import ReleaseCertificate, ValidationStatus
from .validation import PlatformValidator
from .chaos import ChaosEngine
from .security_validation import SecurityValidator
from .certification import CertificationAuthority
from .events import eprph_events, EPRPHEvent, EPRPHEventType

class ReleaseManager:
    """Aggregates test outcomes and issues deployment approval."""
    
    def __init__(self):
        self.validator = PlatformValidator()
        self.chaos = ChaosEngine()
        self.security = SecurityValidator()
        self.cert_authority = CertificationAuthority()
        
    def certify_release(self, version: str, build_id: str, mock_vulnerabilities: List[str] = None) -> Optional[ReleaseCertificate]:
        eprph_events.emit(EPRPHEvent(
            event_type=EPRPHEventType.VALIDATION_STARTED,
            payload={"version": version, "build_id": build_id}
        ))
        
        # 1. Platform Validation
        results = self.validator.validate_all()
        if any(r.status != ValidationStatus.PASSED for r in results):
            return None
            
        eprph_events.emit(EPRPHEvent(event_type=EPRPHEventType.TESTS_COMPLETED))
        
        # 2. Chaos Engineering
        scenarios = self.chaos.run_scenarios()
        if any(not s.is_recovered for s in scenarios):
            return None
            
        eprph_events.emit(EPRPHEvent(event_type=EPRPHEventType.CHAOS_COMPLETED))
        
        # 3. Security Validation
        is_secure = self.security.validate_security(mock_vulnerabilities)
        if not is_secure:
            return None
            
        # 4. Mint Certificate
        cert = self.cert_authority.mint(version, build_id, "CLEAN", 99.9)
        
        eprph_events.emit(EPRPHEvent(
            event_type=EPRPHEventType.RELEASE_CERTIFIED,
            payload={"certificate_id": cert.certificate_id, "signature": cert.signature}
        ))
        
        eprph_events.emit(EPRPHEvent(
            event_type=EPRPHEventType.DEPLOYMENT_APPROVED,
            payload={"version": version}
        ))
        
        return cert
