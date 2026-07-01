import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class PackageType(str, Enum):
    WORKFLOW = "WORKFLOW"
    AGENT = "AGENT"
    PROMPT_PACK = "PROMPT_PACK"
    PLUGIN = "PLUGIN"
    DASHBOARD = "DASHBOARD"

class PackageState(str, Enum):
    DRAFT = "DRAFT"
    REVIEW = "REVIEW"
    PUBLISHED = "PUBLISHED"
    DEPRECATED = "DEPRECATED"
    ARCHIVED = "ARCHIVED"

class CatalogScope(str, Enum):
    PRIVATE = "PRIVATE"
    ENTERPRISE = "ENTERPRISE"
    COMMUNITY = "COMMUNITY"

class Dependency(BaseModel):
    package_id: str
    version_constraint: str = "latest"
    is_optional: bool = False

class PackageManifest(BaseModel):
    package_id: str
    name: str
    version: str
    publisher: str
    tenant_id: str
    type: PackageType
    scope: CatalogScope = CatalogScope.PRIVATE
    description: str = ""
    dependencies: List[Dependency] = Field(default_factory=list)
    permissions: List[str] = Field(default_factory=list)
    target_cyberflow_version: str = ">=4.0.0"

class AutomationPackage(BaseModel):
    manifest: PackageManifest
    state: PackageState = PackageState.DRAFT
    created_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)
    is_signed: bool = False
    is_validated: bool = False

class SecurityScanResult(BaseModel):
    is_safe: bool
    violations: List[str] = Field(default_factory=list)
