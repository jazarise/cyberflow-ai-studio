from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import time
import uuid

class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class DecisionStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PENDING_REVIEW = "PENDING_REVIEW"
    AUTOMATED = "AUTOMATED"
    ABORTED = "ABORTED"
    EXECUTED = "EXECUTED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"

class Priority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class ExecutionMode(str, Enum):
    MANUAL = "MANUAL"
    ASSISTED = "ASSISTED"
    SEMI_AUTONOMOUS = "SEMI_AUTONOMOUS"
    AUTONOMOUS = "AUTONOMOUS"

class PlatformState(BaseModel):
    timestamp: float = Field(default_factory=time.time)
    version: int = 1
    queue_depth: Dict[str, int] = Field(default_factory=dict)
    api_latency_ms: Dict[str, float] = Field(default_factory=dict)
    gpu_utilization_pct: float = 0.0
    ai_cost_usd: float = 0.0
    failed_jobs_count: int = 0
    security_alerts: List[Dict[str, Any]] = Field(default_factory=list)
    pending_reviews: int = 0
    storage_capacity_pct: float = 0.0

class Goal(BaseModel):
    goal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    description: str
    priority: Priority
    dependencies: List[str] = Field(default_factory=list)
    parameters: Dict[str, Any] = Field(default_factory=dict)

class CandidatePlan(BaseModel):
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    action_name: str
    steps: List[str]
    preconditions: List[str]
    estimated_impact: str
    required_permissions: List[str]
    cost_estimate: float
    confidence: float
    rollback_strategy: str

class PolicyResult(BaseModel):
    is_allowed: bool
    requires_approval: bool
    violations: List[str] = Field(default_factory=list)
    policy_reference: str = ""

class RiskAssessment(BaseModel):
    operational_risk: str # e.g., "Low", "High"
    security_risk: str
    cost_impact: float
    user_impact: str
    success_probability: float

class SimulationResult(BaseModel):
    plan_id: str
    predicted_outcome: str
    confidence_interval: tuple[float, float]
    resource_consumption: Dict[str, float]
    side_effects: List[str]
    success_probability: float
    recommendation: str

class ReasoningOutput(BaseModel):
    plan_id: str
    risk: RiskAssessment
    policy: PolicyResult
    simulation: Optional[SimulationResult] = None
    final_confidence_score: float
    final_confidence_level: ConfidenceLevel

class AutonomousDecision(BaseModel):
    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    goal_id: str
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    action_type: str
    plan: CandidatePlan
    reasoning: ReasoningOutput
    status: DecisionStatus = DecisionStatus.PENDING_REVIEW
    execution_mode: ExecutionMode = ExecutionMode.SEMI_AUTONOMOUS

class ApprovalRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    decision: AutonomousDecision
    workflow_id: str
    reason: str
    created_at: float = Field(default_factory=time.time)

class ExecutionResult(BaseModel):
    decision_id: str
    success: bool
    outcome_data: Dict[str, Any] = Field(default_factory=dict)
    rollback_executed: bool = False

class Explanation(BaseModel):
    decision_id: str
    reason: str
    expected_improvement: str
    policy_reference: str
    assumptions: List[str]
    data_used: Dict[str, Any]

class Policy(BaseModel):
    name: str
    require_review: bool = False
    max_cost: float = 5.0
    minimum_confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    allowed_actions: List[str] = Field(default_factory=list)
    denied_actions: List[str] = Field(default_factory=list)
