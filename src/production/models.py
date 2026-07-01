import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class ValidationStatus(str, Enum):
    PENDING = "PENDING"
    PASSED = "PASSED"
    FAILED = "FAILED"

class ValidationResult(BaseModel):
    validation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    component: str
    status: ValidationStatus = ValidationStatus.PENDING
    details: str
    timestamp: float = Field(default_factory=time.time)

class ReleaseCertificate(BaseModel):
    certificate_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    version: str
    build_id: str
    commit_hash: str
    security_status: str
    performance_score: float
    is_production_ready: bool = False
    issued_at: float = Field(default_factory=time.time)
    signature: str = ""

class ChaosScenario(BaseModel):
    scenario_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target_component: str
    failure_type: str
    is_recovered: bool = False

class RecoveryObjective(BaseModel):
    rto_seconds: float
    rpo_seconds: float
    achieved_rto: Optional[float] = None
    achieved_rpo: Optional[float] = None
    passed: bool = False
