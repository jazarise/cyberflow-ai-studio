from typing import List
from .models import AutomationPackage, CatalogScope
from .registry import MarketplaceRegistry
from .events import eam_events, EAMEvent, EAMEventType

class DependencyResolver:
    """Resolves dependencies before installation."""
    
    def __init__(self, registry: MarketplaceRegistry):
        self.registry = registry
        
    def resolve(self, package: AutomationPackage, tenant_id: str) -> List[AutomationPackage]:
        install_queue = []
        for dep in package.manifest.dependencies:
            dep_pkg = self.registry.get_package(dep.package_id)
            if not dep_pkg:
                if not dep.is_optional:
                    eam_events.emit(EAMEvent(
                        event_type=EAMEventType.DEPENDENCY_CONFLICT,
                        package_id=package.manifest.package_id,
                        payload={"missing": dep.package_id}
                    ))
                    raise ValueError(f"Missing required dependency: {dep.package_id}")
                continue
                
            # Cross-tenant dependency check
            if dep_pkg.manifest.scope == CatalogScope.PRIVATE and dep_pkg.manifest.tenant_id != tenant_id:
                eam_events.emit(EAMEvent(
                    event_type=EAMEventType.DEPENDENCY_CONFLICT,
                    package_id=package.manifest.package_id,
                    payload={"conflict": "Cannot depend on private package from another tenant."}
                ))
                raise ValueError("Cross-tenant private dependency denied.")
                
            install_queue.append(dep_pkg)
            
        install_queue.append(package)
        return install_queue
