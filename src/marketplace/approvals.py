from .models import AutomationPackage, PackageState
from .lifecycle import LifecycleManager
from .events import eam_events, EAMEvent, EAMEventType

class ApprovalWorkflow:
    """Gates publication of Enterprise packages."""
    
    def __init__(self, lifecycle: LifecycleManager):
        self.lifecycle = lifecycle
        
    def approve(self, package: AutomationPackage, admin_id: str):
        if package.state == PackageState.REVIEW:
            self.lifecycle.transition(package, PackageState.PUBLISHED)
            eam_events.emit(EAMEvent(
                event_type=EAMEventType.PACKAGE_APPROVED,
                package_id=package.manifest.package_id
            ))
