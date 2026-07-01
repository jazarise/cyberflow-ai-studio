import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class AgentState(str, Enum):
    CREATED = "CREATED"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    FAILED = "FAILED"
    RETIRED = "RETIRED"

class AgentCapability(BaseModel):
    name: str
    description: str

class SandboxConfig(BaseModel):
    allowed_tools: List[str] = Field(default_factory=list)
    memory_limit_mb: int = 512
    network_access: bool = False

class AgentRegistration(BaseModel):
    agent_id: str
    name: str
    version: str
    tenant_id: str
    owner: str
    capabilities: List[AgentCapability] = Field(default_factory=list)
    sandbox: SandboxConfig
    state: AgentState = AgentState.CREATED
    last_heartbeat: float = Field(default_factory=time.time)

class MessageType(str, Enum):
    REQUEST = "REQUEST"
    RESPONSE = "RESPONSE"
    EVENT = "EVENT"
    COMMAND = "COMMAND"
    BROADCAST = "BROADCAST"

class AgentMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType
    sender_id: str
    receiver_id: str
    payload: Dict[str, Any]
    timestamp: float = Field(default_factory=time.time)

class Task(BaseModel):
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    capability_name: str
    payload: Dict[str, Any]
    assigned_agent: Optional[str] = None
    status: str = "PENDING"
