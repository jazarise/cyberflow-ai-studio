import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class SourceType(str, Enum):
    INTERNAL = "INTERNAL"
    ENTERPRISE = "ENTERPRISE"
    EXTERNAL = "EXTERNAL"

class KnowledgeSource(BaseModel):
    source_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    source_type: SourceType
    owner: str = "system"
    tenant_id: str = "global"
    trust_score: float = 0.5
    capabilities: List[str] = Field(default_factory=list)

class ProvenanceRecord(BaseModel):
    source_id: str
    author: str = "unknown"
    timestamp: float = Field(default_factory=time.time)
    confidence: float = 1.0

class KnowledgeResult(BaseModel):
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    provenance: ProvenanceRecord
    score: float = 0.0

class FederatedQuery(BaseModel):
    query_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tenant_id: str
    prompt: str
    target_sources: Optional[List[str]] = None
    min_trust_score: float = 0.0
