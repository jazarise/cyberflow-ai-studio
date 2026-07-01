from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import IntEnum

class LayerZIndex(IntEnum):
    BACKGROUND = 10
    SHAPES = 20
    DIAGRAMS = 30
    ICONS = 40
    ANIMATIONS = 50
    TEXT = 60
    SUBTITLES = 70
    LOGO = 80
    DEBUG = 90

class RenderElement(BaseModel):
    element_id: str
    layer: LayerZIndex
    asset_id: Optional[str] = None
    text_content: Optional[str] = None
    animations: List[str] = Field(default_factory=list)

class RenderScene(BaseModel):
    scene_id: int
    start_time_ms: int
    end_time_ms: int
    duration_ms: int
    elements: List[RenderElement] = Field(default_factory=list)
    transition_out: str = "fade"

class RenderTimeline(BaseModel):
    video_duration_ms: int
    fps: int = 30
    scenes: List[RenderScene] = Field(default_factory=list)
