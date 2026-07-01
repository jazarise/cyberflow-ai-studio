from typing import List
from .models import AutomationPackage, PackageState
from .dependency import DependencyResolver
from .validator import PackageValidator
from .events import eam_events, EAMEvent, EAMEventType

class Installer:
    """Handles extracting and activating packages."""
    
    def __init__(self, resolver: DependencyResolver, validator: PackageValidator):
        self.resolver = resolver
        self.validator = validator
        
    def install(self, package: AutomationPackage, tenant_id: str) -> bool:
        if package.state != PackageState.PUBLISHED:
            raise ValueError("Can only install PUBLISHED packages.")
            
        if not self.validator.validate(package):
            eam_events.emit(EAMEvent(
                event_type=EAMEventType.INSTALLATION_FAILED,
                package_id=package.manifest.package_id
            ))
            return False
            
        try:
            install_queue = self.resolver.resolve(package, tenant_id)
            for pkg_to_install in install_queue:
                # Mock actual file extraction & activation
                eam_events.emit(EAMEvent(
                    event_type=EAMEventType.PACKAGE_INSTALLED,
                    package_id=pkg_to_install.manifest.package_id,
                    tenant_id=tenant_id
                ))
            return True
        except ValueError:
            eam_events.emit(EAMEvent(
                event_type=EAMEventType.INSTALLATION_FAILED,
                package_id=package.manifest.package_id
            ))
            return False
