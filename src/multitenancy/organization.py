import logging
from typing import Dict, Optional
from .models import Organization, PlanType, TenantBranding

logger = logging.getLogger(__name__)

class OrganizationManager:
    def __init__(self):
        # Mock database of organizations
        self.organizations: Dict[str, Organization] = {}

    def create_organization(self, name: str, slug: str, plan: PlanType = PlanType.STARTER) -> Organization:
        org_id = f"org_{slug}"
        if org_id in self.organizations:
            raise ValueError(f"Organization slug '{slug}' is already taken.")
            
        org = Organization(
            org_id=org_id,
            name=name,
            slug=slug,
            plan=plan
        )
        self.organizations[org_id] = org
        logger.info(f"Created organization {org_id} ({name}) on plan {plan}")
        return org

    def get_organization(self, org_id: str) -> Optional[Organization]:
        return self.organizations.get(org_id)

    def update_branding(self, org_id: str, branding: TenantBranding) -> Organization:
        org = self.get_organization(org_id)
        if not org:
            raise ValueError("Organization not found.")
            
        org.branding = branding
        logger.info(f"Updated branding for {org_id}")
        return org
