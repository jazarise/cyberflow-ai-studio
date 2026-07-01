from .models import AutomationPackage, PackageManifest
from .events import eam_events, EAMEvent, EAMEventType

class Packager:
    """Handles creating an AutomationPackage from raw metadata (stubbing zip extraction)."""
    
    def create_package(self, manifest: PackageManifest) -> AutomationPackage:
        package = AutomationPackage(manifest=manifest)
        
        eam_events.emit(EAMEvent(
            event_type=EAMEventType.PACKAGE_CREATED,
            package_id=manifest.package_id,
            tenant_id=manifest.tenant_id,
            publisher=manifest.publisher,
            version=manifest.version
        ))
        
        return package
