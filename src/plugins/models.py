from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Capability(str, Enum):
    AI_PROVIDER = "ai_provider"
    PUBLISHER = "publisher"
    RENDERER = "renderer"
    ANALYTICS = "analytics"
    ASSET_PROVIDER = "asset_provider"

class PluginManifest(BaseModel):
    plugin_id: str
    name: str
    version: str
    author: str
    capabilities: List[Capability]
    entry_point: str = "plugin.py"
    class_name: str
    platform_name: Optional[str] = None # e.g. "youtube", "gemini"
    dependencies: List[str] = Field(default_factory=list)
    
class EventType(str, Enum):
    VIDEO_RENDERED = "VIDEO_RENDERED"
    PUBLISH_COMPLETED = "PUBLISH_COMPLETED"
    QUALITY_CHECK_FAILED = "QUALITY_CHECK_FAILED"
