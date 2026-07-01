from pydantic import BaseModel, Field
from typing import Dict, Any, List

class Keyframe(BaseModel):
    timestamp_ms: int
    properties: Dict[str, float]

class AnimationDef(BaseModel):
    name: str
    duration_ms: int
    easing_type: str = "linear"
    target_properties: List[str]
    start_values: Dict[str, float]
    end_values: Dict[str, float]

class TimelineTrack(BaseModel):
    layer_name: str
    asset_id: str
    keyframes: List[Keyframe] = Field(default_factory=list)

class SceneTimeline(BaseModel):
    scene_id: int
    start_time_ms: int
    end_time_ms: int
    tracks: List[TimelineTrack] = Field(default_factory=list)

class ProjectTimeline(BaseModel):
    total_duration_ms: int
    scenes: List[SceneTimeline] = Field(default_factory=list)
