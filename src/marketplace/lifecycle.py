from .models import AutomationPackage, PackageState
from .events import eam_events, EAMEvent, EAMEventType

class LifecycleManager:
    """Manages the Draft -> Review -> Published state machine."""
    
    def transition(self, package: AutomationPackage, new_state: PackageState):
        package.state = new_state
        
        event_map = {
            PackageState.PUBLISHED: EAMEventType.PACKAGE_PUBLISHED
        }
        
        event_type = event_map.get(new_state)
        if event_type:
            eam_events.emit(EAMEvent(
                event_type=event_type,
                package_id=package.manifest.package_id,
                tenant_id=package.manifest.tenant_id,
                publisher=package.manifest.publisher,
                version=package.manifest.version
            ))
