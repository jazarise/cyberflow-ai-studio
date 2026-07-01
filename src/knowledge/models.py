from pydantic import BaseModel, Field
from typing import List, Optional

class KnowledgeEntry(BaseModel):
    id: str
    topic: str
    tags: List[str] = Field(default_factory=list)
    version: int = 1
    definition: str
    key_terms: List[str] = Field(default_factory=list)
    misconceptions: List[str] = Field(default_factory=list)
    suggested_visuals: List[str] = Field(default_factory=list)
    
class SearchResult(BaseModel):
    entry: KnowledgeEntry
    score: float
