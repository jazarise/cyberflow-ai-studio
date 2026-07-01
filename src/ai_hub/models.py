import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class AIRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    task_type: str
    prompt: str
    required_capabilities: List[str] = Field(default_factory=list)
    max_tokens: int = 1000
    preferred_model: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    budget_usd: Optional[float] = None
    latency_target_ms: Optional[float] = None

class AIResponse(BaseModel):
    request_id: str
    model_used: str
    provider_used: str
    content: str
    token_usage_prompt: int = 0
    token_usage_completion: int = 0
    latency_ms: float = 0.0
    estimated_cost_usd: float = 0.0
    is_cached: bool = False
    fallback_triggered: bool = False
    error: Optional[str] = None

class Capability(BaseModel):
    name: str
    description: str

class ModelMetadata(BaseModel):
    model_id: str
    provider: str
    capabilities: List[str] = Field(default_factory=list)
    context_limit: int
    cost_per_1k_prompt_tokens: float
    cost_per_1k_completion_tokens: float
    is_active: bool = True
    base_latency_ms: float = 500.0

class Quota(BaseModel):
    tenant_id: str
    monthly_budget_usd: float
    current_spend_usd: float = 0.0

class RouteDecision(BaseModel):
    request_id: str
    selected_model: str
    selected_provider: str
    estimated_cost: float
    routing_reason: str
    confidence_score: float

class BenchmarkResult(BaseModel):
    model_id: str
    task_type: str
    accuracy_score: float
    latency_ms: float
    token_efficiency: float
    timestamp: float = Field(default_factory=time.time)
