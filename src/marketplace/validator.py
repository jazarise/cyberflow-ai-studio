from .models import AutomationPackage
from .security_scan import SecurityScanner
from .compatibility import CompatibilityChecker
from .events import eam_events, EAMEvent, EAMEventType

class PackageValidator:
    """Validates the package before publication or installation."""
    
    def __init__(self, scanner: SecurityScanner):
        self.scanner = scanner
        
    def validate(self, package: AutomationPackage) -> bool:
        scan_result = self.scanner.scan(package)
        if not scan_result.is_safe:
            eam_events.emit(EAMEvent(
                event_type=EAMEventType.VALIDATION_FAILED,
                package_id=package.manifest.package_id
            ))
            return False
            
        package.is_validated = True
        eam_events.emit(EAMEvent(
            event_type=EAMEventType.PACKAGE_VALIDATED,
            package_id=package.manifest.package_id
        ))
        return True
