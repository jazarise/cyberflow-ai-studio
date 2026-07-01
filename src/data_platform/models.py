import time
import uuid
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from enum import Enum

class SecurityClassification(str, Enum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"

class AccessLevel(str, Enum):
    READ = "READ"
    WRITE = "WRITE"
    ADMIN = "ADMIN"

class DatasetVersion(BaseModel):
    version_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    dataset_id: str
    version_number: int
    created_at: float = Field(default_factory=time.time)
    author: str
    schema_changes: List[str] = Field(default_factory=list)
    row_count: int = 0
    storage_path: str = ""

class DatasetMetadata(BaseModel):
    technical_schema: Dict[str, str] = Field(default_factory=dict)
    refresh_frequency: str = "daily"
    classification: SecurityClassification = SecurityClassification.INTERNAL
    owner: str = "system"
    tags: List[str] = Field(default_factory=list)

class Dataset(BaseModel):
    dataset_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    tenant_id: str = "global"
    metadata: DatasetMetadata = Field(default_factory=DatasetMetadata)
    current_version: int = 0
    versions: List[DatasetVersion] = Field(default_factory=list)
    quality_score: float = 1.0

class QualityReport(BaseModel):
    dataset_id: str
    version_number: int
    completeness: float = 1.0
    accuracy: float = 1.0
    consistency: float = 1.0
    freshness: float = 1.0
    overall_score: float = 1.0
    issues: List[str] = Field(default_factory=list)

class LineageNode(BaseModel):
    node_id: str
    node_type: str # 'dataset', 'service', 'job'
    name: str

class LineageEdge(BaseModel):
    source_id: str
    target_id: str
    transformation_type: str = "read"
