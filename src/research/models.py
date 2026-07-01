from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class RawSourceData(BaseModel):
    source_name: str
    content: str
    url: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TrendTopic(BaseModel):
    name: str
    growth_score: int
    education_score: int
    difficulty: str
    summary: str
    source_references: List[str] = Field(default_factory=list)

class TopicCluster(BaseModel):
    cluster_name: str
    topics: List[TrendTopic]
    overall_score: int = 0
    priority: str = "Low"
    is_duplicate: bool = False
    recommended_domain: Optional[str] = None
    
class ResearchReport(BaseModel):
    job_id: str
    clusters: List[TopicCluster]
    summary_stats: Dict[str, Any] = Field(default_factory=dict)
