from pydantic import BaseModel, Field
from typing import List, Optional

class VisualAsset(BaseModel):
    id: str
    filepath: str
    category: str
    tags: List[str] = Field(default_factory=list)
    format: str

class AnimationPlan(BaseModel):
    object_id: str
    animation: str
    duration: float

class SubtitlePlan(BaseModel):
    text: str
    start: float
    end: float
    highlight_keywords: List[str] = Field(default_factory=list)

class VisualObject(BaseModel):
    id: str
    asset_ref: str
    x_percent: float = 50.0
    y_percent: float = 50.0
    scale: float = 1.0

class ScenePlan(BaseModel):
    id: int
    start: float
    end: float
    duration: float
    background: str = "default_dark"
    transition: str = "cut"
    objects: List[VisualObject] = Field(default_factory=list)
    animations: List[AnimationPlan] = Field(default_factory=list)
    subtitles: List[SubtitlePlan] = Field(default_factory=list)

class VisualPlan(BaseModel):
    lesson_id: str
    video_duration: float
    scenes: List[ScenePlan] = Field(default_factory=list)
