import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class IncidentState(str, Enum):
    DETECTED = "DETECTED"
    MITIGATED = "MITIGATED"
    RESOLVED = "RESOLVED"

class PlatformMetric(BaseModel):
    service_id: str
    metric_name: str
    value: float
    timestamp: float = Field(default_factory=time.time)

class TopologyNode(BaseModel):
    service_id: str
    dependencies: List[str] = Field(default_factory=list)
    is_healthy: bool = True

class Anomaly(BaseModel):
    anomaly_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    service_id: str
    description: str
    timestamp: float = Field(default_factory=time.time)

class Playbook(BaseModel):
    playbook_id: str
    name: str
    risk_level: str
    actions: List[str]

class ActionRecommendation(BaseModel):
    recommendation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    incident_id: str
    playbook: Playbook
    confidence: float
    expected_impact: str

class Incident(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    severity: Severity
    affected_systems: List[str]
    root_cause_service: Optional[str] = None
    state: IncidentState = IncidentState.DETECTED
    created_at: float = Field(default_factory=time.time)
    resolved_at: Optional[float] = None
    anomalies: List[Anomaly] = Field(default_factory=list)
    actions_taken: List[str] = Field(default_factory=list)

class SLAConfig(BaseModel):
    service_id: str
    max_mttr_seconds: int = 3600
