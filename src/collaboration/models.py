import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class GoalState(str, Enum):
    PENDING = "PENDING"
    DECOMPOSING = "DECOMPOSING"
    DELEGATING = "DELEGATING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ConsensusProtocol(str, Enum):
    MAJORITY_VOTE = "MAJORITY_VOTE"
    CONFIDENCE_WEIGHTED = "CONFIDENCE_WEIGHTED"
    UNANIMOUS = "UNANIMOUS"

class Team(BaseModel):
    team_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    goal_id: str
    member_agent_ids: List[str] = Field(default_factory=list)
    created_at: float = Field(default_factory=time.time)

class DecomposedTask(BaseModel):
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    capability_required: str
    payload: Dict[str, Any]
    dependencies: List[str] = Field(default_factory=list) # List of task_ids
    assigned_agent_id: Optional[str] = None
    status: str = "PENDING"

class Goal(BaseModel):
    goal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    tenant_id: str
    state: GoalState = GoalState.PENDING
    tasks: List[DecomposedTask] = Field(default_factory=list)
    
class SharedContext(BaseModel):
    context_id: str
    tenant_id: str
    version: int = 1
    data: Dict[str, Any] = Field(default_factory=dict)
    
class ConsensusVote(BaseModel):
    agent_id: str
    proposal_id: str
    confidence: float
