from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class AssetType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    FONT = "font"
    TEMPLATE = "template"
    AI_ASSET = "ai_asset"

class AssetMetadata(BaseModel):
    file_size_bytes: int = 0
    mime_type: str = ""
    extension: str = ""
    width: Optional[int] = None
    height: Optional[int] = None
    duration_seconds: Optional[float] = None
    custom: Dict[str, Any] = Field(default_factory=dict)

class AssetVersion(BaseModel):
    version: int
    uploader: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    checksum: str = ""
    change_reason: str = "Initial upload"
    metadata: AssetMetadata = Field(default_factory=AssetMetadata)

class Asset(BaseModel):
    asset_id: str
    asset_type: AssetType
    filename: str
    tags: List[str] = Field(default_factory=list)
    versions: List[AssetVersion] = Field(default_factory=list)
    active_version: int = 1
    
class AssetSearchQuery(BaseModel):
    keyword: Optional[str] = None
    asset_types: List[AssetType] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    uploader: Optional[str] = None
