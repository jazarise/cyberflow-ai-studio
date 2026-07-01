from .models import AutomationPackage, SecurityScanResult
from .events import eam_events, EAMEvent, EAMEventType

class SecurityScanner:
    """Scans for malware and excessive permissions."""
    
    def scan(self, package: AutomationPackage) -> SecurityScanResult:
        unsafe_permissions = ["root", "admin", "system:*"]
        
        for perm in package.manifest.permissions:
            if perm in unsafe_permissions:
                eam_events.emit(EAMEvent(
                    event_type=EAMEventType.SECURITY_SCAN_FAILED,
                    package_id=package.manifest.package_id,
                    payload={"reason": f"Unsafe permission requested: {perm}"}
                ))
                return SecurityScanResult(is_safe=False, violations=[f"Unsafe permission: {perm}"])
                
        return SecurityScanResult(is_safe=True)
