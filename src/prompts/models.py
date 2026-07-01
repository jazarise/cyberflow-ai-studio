from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class PromptVersion(BaseModel):
    prompt_id: str
    version: int
    content: str
    owner: str
    creation_date: datetime = Field(default_factory=datetime.utcnow)
    status: str = "Draft" # Draft, Review, Approved, Production, Archived
    models: List[str] = Field(default_factory=list)
    category: str
    tags: List[str] = Field(default_factory=list)
    change_summary: str = "Initial version"
    
class PromptDeployment(BaseModel):
    prompt_id: str
    active_version: int
    last_deployed: datetime = Field(default_factory=datetime.utcnow)
    deployed_by: str
    
class ValidationReport(BaseModel):
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
