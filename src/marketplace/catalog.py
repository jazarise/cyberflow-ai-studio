from typing import List
from .models import AutomationPackage, CatalogScope
from .registry import MarketplaceRegistry

class CatalogManager:
    """Filters registry by scope and tenant access."""
    
    def __init__(self, registry: MarketplaceRegistry):
        self.registry = registry
        
    def search(self, tenant_id: str, scope: CatalogScope = None) -> List[AutomationPackage]:
        results = []
        for pkg in self.registry.packages.values():
            # Respect Tenant Private vs Public
            if pkg.manifest.scope == CatalogScope.PRIVATE and pkg.manifest.tenant_id != tenant_id:
                continue
            if scope and pkg.manifest.scope != scope:
                continue
            results.append(pkg)
        return results
