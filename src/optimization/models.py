import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class ApprovalState(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    AUTO_APPROVED = "AUTO_APPROVED"

class OptimizationCategory(str, Enum):
    AUTO_APPROVE = "AUTO_APPROVE"
    REQUIRES_APPROVAL = "REQUIRES_APPROVAL"
    DENIED = "DENIED"

class OptimizationOpportunity(BaseModel):
    opportunity_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    target_component: str
    metric_name: str
    current_value: float
    threshold_value: float
    detected_at: float = Field(default_factory=time.time)

class OptimizationPlan(BaseModel):
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    opportunity_id: str
    action_type: str
    target_component: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    expected_benefit: str
    estimated_cost_usd: float = 0.0
    risk_level: str = "LOW"
    confidence_score: float = 0.0
    rollback_strategy: str
    dependencies: List[str] = Field(default_factory=list)
    category: OptimizationCategory = OptimizationCategory.REQUIRES_APPROVAL
    approval_state: ApprovalState = ApprovalState.PENDING

class OptimizationOutcome(BaseModel):
    plan_id: str
    success: bool
    actual_impact: str
    cost_savings_usd: float = 0.0
    latency_change_ms: float = 0.0
    side_effects: List[str] = Field(default_factory=list)
    measured_at: float = Field(default_factory=time.time)
