import logging
from typing import Dict
from .models import Organization, PlanType, PlanLimits
from .events import tenant_events, TenantEvent, TenantEventType

logger = logging.getLogger(__name__)

# Hardcoded limits for MVP
PLAN_LIMITS: Dict[PlanType, PlanLimits] = {
    PlanType.STARTER: PlanLimits(max_storage_gb=10, max_ai_jobs=100, max_users=2),
    PlanType.PRO: PlanLimits(max_storage_gb=500, max_ai_jobs=10000, max_users=25),
    PlanType.ENTERPRISE: PlanLimits(max_storage_gb=999999, max_ai_jobs=9999999, max_users=9999)
}

class QuotaExceededException(Exception):
    pass

class QuotaEnforcer:
    def __init__(self):
        pass

    def check_ai_job_quota(self, org: Organization):
        limits = PLAN_LIMITS[org.plan]
        if org.usage.ai_jobs >= limits.max_ai_jobs:
            logger.error(f"Quota exceeded: {org.org_id} attempted AI job but is at limit ({limits.max_ai_jobs}).")
            
            tenant_events.emit(TenantEvent(
                event_type=TenantEventType.QUOTA_EXCEEDED,
                tenant_id=org.org_id,
                payload={"metric": "ai_jobs", "limit": limits.max_ai_jobs}
            ))
            
            raise QuotaExceededException(f"AI Jobs quota exceeded for {org.plan.value} plan.")
            
    def increment_ai_jobs(self, org: Organization):
        self.check_ai_job_quota(org)
        org.usage.ai_jobs += 1
