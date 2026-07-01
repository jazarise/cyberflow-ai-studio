import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class ResourceType(str, Enum):
    AGENT = "AGENT"
    WORKER = "WORKER"
    MODEL = "MODEL"
    WORKFLOW = "WORKFLOW"
    PLUGIN = "PLUGIN"
    API = "API"

class HealthStatus(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNHEALTHY = "UNHEALTHY"
    OFFLINE = "OFFLINE"

class ResourceNode(BaseModel):
    resource_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: ResourceType
    name: str
    tenant_id: str
    version: str = "1.0.0"
    health: HealthStatus = HealthStatus.HEALTHY
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_heartbeat: float = Field(default_factory=time.time)

class TelemetryPacket(BaseModel):
    resource_id: str
    metric_name: str
    value: float
    timestamp: float = Field(default_factory=time.time)

class AutoscalingAction(str, Enum):
    SCALE_UP = "SCALE_UP"
    SCALE_DOWN = "SCALE_DOWN"
    NO_ACTION = "NO_ACTION"

class AutonomousAction(BaseModel):
    action_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target_resource_id: str
    action_type: str
    reason: str
