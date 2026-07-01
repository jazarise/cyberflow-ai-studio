from .models import AutomationPackage, PackageState
from .registry import MarketplaceRegistry
from .lifecycle import LifecycleManager
from .signing import SigningEngine

class Publisher:
    """Orchestrates moving a package into the registry."""
    
    def __init__(self, registry: MarketplaceRegistry, lifecycle: LifecycleManager, signer: SigningEngine):
        self.registry = registry
        self.lifecycle = lifecycle
        self.signer = signer
        
    def publish(self, package: AutomationPackage):
        self.signer.sign(package)
        self.registry.register(package)
        # Bypassing approval step for direct publish in this simple mock
        self.lifecycle.transition(package, PackageState.PUBLISHED)
