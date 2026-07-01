from pydantic import BaseModel, Field
from typing import Dict, Any, List
import time

class ValidationReport(BaseModel):
    version: str
    is_valid: bool
    subsystem_status: Dict[str, str] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class BenchmarkResult(BaseModel):
    version: str
    metrics: Dict[str, float] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=time.time)

class ReleaseCandidate(BaseModel):
    version: str
    validation_report: ValidationReport
    benchmark_result: BenchmarkResult
    approved_for_ga: bool = False
