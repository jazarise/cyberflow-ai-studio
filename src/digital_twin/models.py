import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class ResourceDefinition(BaseModel):
    cpu_cores: float = 0.0
    memory_gb: float = 0.0
    gpu_count: int = 0
    network_mbps: float = 0.0
    cost_per_hour_usd: float = 0.0

class ComponentState(BaseModel):
    component_id: str
    component_type: str # e.g., "api", "worker", "database", "queue"
    status: str = "healthy"
    capacity: ResourceDefinition = Field(default_factory=ResourceDefinition)
    utilization_pct: float = 0.0
    metrics: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    configuration: Dict[str, Any] = Field(default_factory=dict)

class PlatformStateSnapshot(BaseModel):
    snapshot_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    version: int
    timestamp: float = Field(default_factory=time.time)
    components: Dict[str, ComponentState] = Field(default_factory=dict)
    global_metrics: Dict[str, Any] = Field(default_factory=dict)

class Scenario(BaseModel):
    scenario_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    target_components: List[str] = Field(default_factory=list)

class SimulationResult(BaseModel):
    simulation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scenario_id: str
    baseline_snapshot_id: str
    simulated_snapshot_id: str
    expected_outcomes: Dict[str, Any] = Field(default_factory=dict)
    resource_consumption: Dict[str, float] = Field(default_factory=dict)
    cost_delta_usd: float = 0.0
    confidence_interval: tuple[float, float]
    side_effects: List[str] = Field(default_factory=list)
    success_probability: float

class Forecast(BaseModel):
    forecast_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metric_name: str
    predicted_values: List[float]
    time_horizon_hours: int
    confidence_score: float
    recommendation: Optional[str] = None
