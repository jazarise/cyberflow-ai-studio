from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
import time

class HealthState(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    OFFLINE = "OFFLINE"

class SubsystemHealth(BaseModel):
    name: str
    state: HealthState
    message: str = ""
    last_checked: float = Field(default_factory=time.time)

class SystemMetrics(BaseModel):
    cpu_percent: float = 0.0
    memory_used_gb: float = 0.0
    disk_used_gb: float = 0.0
    active_jobs: int = 0
    queued_jobs: int = 0
    failed_jobs: int = 0

class AuditRecord(BaseModel):
    timestamp: float = Field(default_factory=time.time)
    user: str
    action: str
    resource: str
    outcome: str

class CostEstimate(BaseModel):
    provider: str
    amount_usd: float
    usage_metric: str

class AlertSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

class Alert(BaseModel):
    alert_id: str
    timestamp: float = Field(default_factory=time.time)
    severity: AlertSeverity
    source: str
    message: str
    resolved: bool = False
