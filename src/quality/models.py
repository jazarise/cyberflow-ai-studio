from pydantic import BaseModel, Field
from enum import Enum
from typing import Dict, Any

class ValidationCategory(str, Enum):
    TECHNICAL = "technical"
    EDUCATIONAL = "education"
    ENGAGEMENT = "engagement"
    BRAND = "brand"
    PLATFORM = "platform"

class ValidationResult(BaseModel):
    category: ValidationCategory
    score: int = Field(..., ge=0, le=100)
    feedback: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class QAScorecard(BaseModel):
    technical: int = 0
    education: int = 0
    engagement: int = 0
    brand: int = 0
    platform: int = 0
    overall: int = 0
    approved: bool = False
    
    @property
    def passed(self) -> bool:
        return self.approved
