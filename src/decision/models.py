import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class DecisionContext(BaseModel):
    goal: str
    tenant_id: str
    constraints: Dict[str, Any] = Field(default_factory=dict)
    budget: float = 0.0
    preferences: Dict[str, float] = Field(default_factory=dict)

class RiskProfile(BaseModel):
    success_probability: float
    financial_impact: float
    sla_impact: str
    compliance_risk: str

class Alternative(BaseModel):
    alternative_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    estimated_cost: float
    estimated_latency_ms: float
    risk_profile: Optional[RiskProfile] = None
    score: float = 0.0

class DecisionExplanation(BaseModel):
    selected_alternative_id: str
    rejected_alternatives: List[str]
    reasoning: str
    policies_evaluated: List[str]

class DecisionOutcome(BaseModel):
    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    context: DecisionContext
    alternatives: List[Alternative]
    selected_alternative: Optional[Alternative] = None
    explanation: Optional[DecisionExplanation] = None
    confidence_score: float = 0.0
    is_approved: bool = False
    timestamp: float = Field(default_factory=time.time)
