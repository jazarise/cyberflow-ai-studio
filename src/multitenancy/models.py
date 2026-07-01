from enum import Enum
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import time

class PlanType(str, Enum):
    STARTER = "STARTER"
    PRO = "PRO"
    ENTERPRISE = "ENTERPRISE"

class TenantStatus(str, Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"

class TenantBranding(BaseModel):
    name: str = "My Organization"
    logo_url: Optional[str] = None
    theme_primary_color: str = "#000000"
    font: str = "Inter"

class PlanLimits(BaseModel):
    max_storage_gb: int
    max_ai_jobs: int
    max_users: int

class QuotaUsage(BaseModel):
    storage_gb: float = 0.0
    ai_jobs: int = 0
    users: int = 0

class Organization(BaseModel):
    org_id: str
    name: str
    slug: str
    plan: PlanType = PlanType.STARTER
    status: TenantStatus = TenantStatus.ACTIVE
    branding: TenantBranding = Field(default_factory=TenantBranding)
    usage: QuotaUsage = Field(default_factory=QuotaUsage)
    created_at: float = Field(default_factory=time.time)

class TenantContext(BaseModel):
    tenant_id: str
    user_id: Optional[str] = None
    request_id: Optional[str] = None
