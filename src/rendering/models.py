from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
import time

class JobStatus(str, Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    RENDERING = "RENDERING"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class WorkerStatus(str, Enum):
    IDLE = "IDLE"
    BUSY = "BUSY"
    OFFLINE = "OFFLINE"

class RenderJob(BaseModel):
    job_id: str
    priority: int = 0  # Higher number = higher priority
    resolution: str = "1080p"
    assets: List[str] = Field(default_factory=list)
    brand: str = "default"
    status: JobStatus = JobStatus.PENDING
    assigned_worker_id: Optional[str] = None
    created_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)
    retry_count: int = 0
    output_path: Optional[str] = None
    
    # Custom comparison for PriorityQueue
    def __lt__(self, other):
        # We want higher priority to come first. If same, older jobs come first.
        if self.priority != other.priority:
            return self.priority > other.priority
        return self.created_at < other.created_at

class WorkerNode(BaseModel):
    worker_id: str
    cpu_cores: int = 4
    gpu: Optional[str] = None
    ram_gb: int = 16
    status: WorkerStatus = WorkerStatus.IDLE
    current_job_id: Optional[str] = None
    last_heartbeat: float = Field(default_factory=time.time)
