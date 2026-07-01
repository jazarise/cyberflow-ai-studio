import logging
from typing import Dict, List
from .marketplace import MarketplaceRegistry

logger = logging.getLogger(__name__)

class IntegrationManager:
    """Manages active tenant connections to third-party services."""
    
    def __init__(self, marketplace: MarketplaceRegistry):
        self.marketplace = marketplace
        # Maps tenant_id -> list of active integration IDs
        self.active_integrations: Dict[str, List[str]] = {}
        
    def install(self, tenant_id: str, integration_id: str) -> bool:
        integration = self.marketplace.get(integration_id)
        if not integration:
            logger.error(f"Integration {integration_id} not found in marketplace.")
            return False
            
        if tenant_id not in self.active_integrations:
            self.active_integrations[tenant_id] = []
            
        if integration_id not in self.active_integrations[tenant_id]:
            self.active_integrations[tenant_id].append(integration_id)
            logger.info(f"Successfully installed {integration.name} for tenant {tenant_id}")
            
        return True
        
    def get_installed(self, tenant_id: str) -> List[str]:
        return self.active_integrations.get(tenant_id, [])
