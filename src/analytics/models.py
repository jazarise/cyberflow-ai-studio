from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import time

class MetricPoint(BaseModel):
    name: str
    value: float
    timestamp: float = Field(default_factory=time.time)
    tenant_id: str
    tags: Dict[str, str] = Field(default_factory=dict)

class KPI(BaseModel):
    name: str
    current_value: float
    target_value: Optional[float] = None
    trend: str = "stable" # up, down, stable

class ForecastResult(BaseModel):
    metric_name: str
    predicted_value_next_30d: float
    confidence: float

class Recommendation(BaseModel):
    title: str
    description: str
    estimated_impact: str
