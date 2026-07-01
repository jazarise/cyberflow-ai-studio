from pydantic import BaseModel, Field
from typing import Dict, List, Optional

class VisualIdentity(BaseModel):
    colors: Dict[str, str] = Field(default_factory=dict)
    fonts: Dict[str, str] = Field(default_factory=dict)
    logo_path: Optional[str] = None
    intro_template: Optional[str] = None
    
class PublishingSettings(BaseModel):
    enabled_platforms: List[str] = Field(default_factory=list)
    credentials_ref: str = "default"
    
class CurriculumSettings(BaseModel):
    curriculum_path: str = "data/curricula/default.yaml"
    knowledge_base_path: str = "knowledge_base/default"

class BrandConfig(BaseModel):
    brand_name: str
    brand_id: str
    visual_identity: VisualIdentity = Field(default_factory=VisualIdentity)
    publishing: PublishingSettings = Field(default_factory=PublishingSettings)
    curriculum: CurriculumSettings = Field(default_factory=CurriculumSettings)
    schedule: List[str] = Field(default_factory=list) # e.g. ["Monday", "Wednesday"]
