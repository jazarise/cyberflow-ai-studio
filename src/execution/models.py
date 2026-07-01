import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class ExecutionState(str, Enum):
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RECOVERING = "RECOVERING"
    ROLLING_BACK = "ROLLING_BACK"

class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class ExecutionContext(BaseModel):
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    plan_id: str
    tenant_id: str
    state: ExecutionState = ExecutionState.INITIALIZING
    active_tasks: List[str] = Field(default_factory=list)
    agent_assignments: Dict[str, str] = Field(default_factory=dict) # task_id -> agent_id
    completed_tasks: List[str] = Field(default_factory=list)
    failed_tasks: List[str] = Field(default_factory=list)
    shared_context_refs: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)

class Checkpoint(BaseModel):
    checkpoint_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    execution_id: str
    timestamp: float = Field(default_factory=time.time)
    context_snapshot: ExecutionContext

class ApprovalRequest(BaseModel):
    approval_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    execution_id: str
    task_id: str
    reason: str
    status: ApprovalStatus = ApprovalStatus.PENDING

class RetryPolicy(BaseModel):
    max_retries: int = 3
    backoff_seconds: int = 5
