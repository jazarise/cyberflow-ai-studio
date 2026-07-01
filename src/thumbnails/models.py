from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ThumbnailConcept(BaseModel):
    topic: str
    emotion: str
    headline: str
    keywords: List[str]

class ThumbnailLayout(BaseModel):
    name: str
    background_type: str = "gradient" # gradient, solid, image
    elements: List[str] = [] # text, icon, logo, image

class ThumbnailScore(BaseModel):
    variant: str
    readability: int = 0
    contrast: int = 0
    brand: int = 0
    visual_balance: int = 0
    keyword_emphasis: int = 0
    click_appeal: int = 0
    overall: int = 0

class ThumbnailVariant(BaseModel):
    variant_id: str
    concept: ThumbnailConcept
    layout: ThumbnailLayout
    image_path: str
    score: Optional[ThumbnailScore] = None

class ThumbnailResult(BaseModel):
    selected_path: str
    variant_paths: List[str]
    metadata_path: str
