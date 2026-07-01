import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class MemoryType(str, Enum):
    WORKING = "WORKING"
    EPISODIC = "EPISODIC"
    SEMANTIC = "SEMANTIC"
    PROCEDURAL = "PROCEDURAL"
    TEAM = "TEAM"
    TENANT = "TENANT"

class Provenance(BaseModel):
    created_by: str
    source: str
    timestamp: float = Field(default_factory=time.time)

class RetentionPolicy(BaseModel):
    expires_at: Optional[float] = None
    is_archivable: bool = True

class MemoryEntry(BaseModel):
    memory_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    memory_type: MemoryType
    owner_id: str
    tenant_id: str
    content: Any
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    provenance: Provenance
    retention: RetentionPolicy = Field(default_factory=RetentionPolicy)
    timestamp: float = Field(default_factory=time.time)
    version: int = 1

class MemoryQuery(BaseModel):
    tenant_id: str
    owner_id: Optional[str] = None
    memory_type: Optional[MemoryType] = None
    semantic_query: Optional[str] = None
    keyword_query: Optional[str] = None
    limit: int = 10
