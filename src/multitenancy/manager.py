import logging
from typing import Optional

from .organization import OrganizationManager
from .provisioning import TenantProvisioner
from .quotas import QuotaEnforcer
from .isolation import IsolationManager
from .tenant import TenantContextManager
from .models import Organization, PlanType

logger = logging.getLogger(__name__)

class MultiTenantManager:
    """Facade for the Multi-Tenant SaaS Platform."""
    def __init__(self):
        self.organizations = OrganizationManager()
        self.provisioner = TenantProvisioner()
        self.quotas = QuotaEnforcer()
        self.isolation = IsolationManager()

    def onboard_tenant(self, name: str, slug: str, plan: PlanType = PlanType.STARTER) -> Organization:
        """Complete workflow to create and provision a new tenant."""
        # 1. Create Organization Record
        org = self.organizations.create_organization(name, slug, plan)
        
        # 2. Provision Infrastructure
        success = self.provisioner.provision_new_tenant(org)
        
        if not success:
            logger.error(f"Failed to onboard tenant {slug}. Provisioning failed.")
            
        return org
