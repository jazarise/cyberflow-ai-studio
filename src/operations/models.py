from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class Alert(BaseModel):
    id: str
    component: str
    severity: AlertSeverity
    message: str
    timestamp: str

class RetryPolicy(BaseModel):
    max_retries: int = 3
    base_delay_seconds: int = 2
    exponential_backoff: bool = True

class BackupRecord(BaseModel):
    id: str
    timestamp: str
    path: str
    size_bytes: int
    status: str

class Checkpoint(BaseModel):
    job_id: str
    state_name: str
    payload: Dict[str, Any]
    timestamp: str
