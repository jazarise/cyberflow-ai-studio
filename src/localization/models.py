from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class GlossaryTerm(BaseModel):
    term: str
    target: str
    protected: bool = True
    context: Optional[str] = None

class LanguageConfig(BaseModel):
    language_code: str
    name: str
    voice_profile: Optional[str] = None
    subtitle_style: Optional[str] = None
    youtube_channel: Optional[str] = None
    
class LocalizedScript(BaseModel):
    language_code: str
    title: str
    hook: str
    body: List[str]
    cta: str
    keywords: List[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)
