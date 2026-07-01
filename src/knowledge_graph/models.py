from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import time

class Entity(BaseModel):
    entity_id: str
    type: str # e.g., 'CVE', 'Technique', 'Lesson'
    name: str
    tenant_id: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0

class Relationship(BaseModel):
    rel_id: str
    source_id: str
    target_id: str
    type: str # e.g., 'affects', 'mitigated_by'
    tenant_id: str
    properties: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0

class GraphQuery(BaseModel):
    root_entity_id: str
    max_depth: int = 2
    edge_types: Optional[List[str]] = None
