from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class PublishMetadata(BaseModel):
    title: str
    description: str
    hashtags: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    category: Optional[str] = None
    visibility: str = "public"
    publish_at: Optional[datetime] = None  # Support scheduling

class PublishStatus(BaseModel):
    platform: str
    success: bool
    media_id: Optional[str] = None
    url: Optional[str] = None
    error_message: Optional[str] = None
