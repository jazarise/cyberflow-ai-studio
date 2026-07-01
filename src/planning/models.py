import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class PlanState(str, Enum):
    DRAFT = "DRAFT"
    VALIDATING = "VALIDATING"
    APPROVED = "APPROVED"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REPLANNED = "REPLANNED"

class NodeState(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class PlanNode(BaseModel):
    node_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    capability_required: str
    payload: Dict[str, Any] = Field(default_factory=dict)
    state: NodeState = NodeState.PENDING
    dependencies: List[str] = Field(default_factory=list) # List of node_ids that must complete first
    estimated_duration_seconds: int = 0
    assigned_agent: Optional[str] = None
    
class RiskAssessment(BaseModel):
    risk_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    probability: float
    impact: str
    mitigation: str
    
class PlanExplanation(BaseModel):
    reasoning: str
    optimizations_applied: List[str] = Field(default_factory=list)

class ExecutionPlan(BaseModel):
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    tenant_id: str
    version: int = 1
    state: PlanState = PlanState.DRAFT
    nodes: Dict[str, PlanNode] = Field(default_factory=dict)
    risks: List[RiskAssessment] = Field(default_factory=list)
    explanation: Optional[PlanExplanation] = None
    created_at: float = Field(default_factory=time.time)
