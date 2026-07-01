from typing import Dict, List, Optional
from .models import AutomationPackage, CatalogScope

class MarketplaceRegistry:
    """Central store of all registered packages."""
    
    def __init__(self):
        # Maps package_id -> AutomationPackage
        self.packages: Dict[str, AutomationPackage] = {}
        
    def register(self, package: AutomationPackage):
        self.packages[package.manifest.package_id] = package
        
    def get_package(self, package_id: str) -> Optional[AutomationPackage]:
        return self.packages.get(package_id)
