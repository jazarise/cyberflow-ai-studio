import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class PlatformState(str, Enum):
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    DEGRADED = "DEGRADED"
    SHUTTING_DOWN = "SHUTTING_DOWN"
    FAILED = "FAILED"

class SubsystemStatus(str, Enum):
    HEALTHY = "HEALTHY"
    UNHEALTHY = "UNHEALTHY"
    UNKNOWN = "UNKNOWN"

class IdentityContext(BaseModel):
    user_id: str
    tenant_id: str
    roles: List[str]
    is_authenticated: bool

class ApiRequest(BaseModel):
    path: str
    method: str
    headers: Dict[str, str] = Field(default_factory=dict)
    body: Dict[str, Any] = Field(default_factory=dict)
    identity: Optional[IdentityContext] = None

class ApiResponse(BaseModel):
    status_code: int
    body: Dict[str, Any]

class DiagnosticReport(BaseModel):
    platform_state: PlatformState
    subsystems: Dict[str, SubsystemStatus]
    issues: List[str] = Field(default_factory=list)
    timestamp: float = Field(default_factory=time.time)
