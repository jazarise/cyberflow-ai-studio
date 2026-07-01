import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class OptimizationTarget(str, Enum):
    PROMPT = "PROMPT"
    WORKFLOW = "WORKFLOW"
    ROUTING = "ROUTING"
    AGENT = "AGENT"
    KNOWLEDGE = "KNOWLEDGE"

class OptimizationOpportunity(BaseModel):
    opportunity_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target: OptimizationTarget
    description: str
    tenant_id: str
    confidence_score: float
    estimated_impact: str
    risk_level: str

class OptimizationProposal(BaseModel):
    proposal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    opportunity_id: str
    target: OptimizationTarget
    tenant_id: str
    current_state: Any
    proposed_state: Any
    rationale: str

class RolloutState(str, Enum):
    PENDING = "PENDING"
    SIMULATING = "SIMULATING"
    EXPERIMENTING = "EXPERIMENTING"
    ROLLING_OUT = "ROLLING_OUT"
    DEPLOYED = "DEPLOYED"
    ROLLING_BACK = "ROLLING_BACK"
    ROLLED_BACK = "ROLLED_BACK"
    REJECTED = "REJECTED"

class Experiment(BaseModel):
    experiment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    proposal_id: str
    tenant_id: str
    state: RolloutState = RolloutState.PENDING
    control_metrics: Dict[str, float] = Field(default_factory=dict)
    candidate_metrics: Dict[str, float] = Field(default_factory=dict)
    is_winner: Optional[bool] = None
    created_at: float = Field(default_factory=time.time)
