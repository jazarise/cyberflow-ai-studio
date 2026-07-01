from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

class Variant(BaseModel):
    variant_id: str
    content: Any # Could be a string (Title) or dict (Thumbnail metadata)
    metrics: Dict[str, float] = Field(default_factory=dict)

class ExperimentConfig(BaseModel):
    experiment_id: str
    job_id: str
    experiment_type: str # e.g., "Title", "Thumbnail"
    objective: str # e.g., "Increase CTR"
    success_metric: str # e.g., "ctr"
    confidence_threshold: float = 95.0
    minimum_samples: int = 1000

class StatisticalResult(BaseModel):
    winner_variant_id: Optional[str]
    confidence_percentage: float
    uplift_percentage: float
    effect_size: float
    is_significant: bool
    summary: str

class ExperimentRecord(BaseModel):
    experiment_id: str
    config: ExperimentConfig
    variants: List[Variant] = Field(default_factory=list)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: str = "PLANNED" # PLANNED, RUNNING, COMPLETED, FAILED
    result: Optional[StatisticalResult] = None
