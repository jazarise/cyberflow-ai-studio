from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from src.curriculum.models import LessonNode, Domain

class PlannedLesson(BaseModel):
    lesson: LessonNode
    planned_publish_date: date
    status: str = "QUEUED" # QUEUED, GENERATING, REVIEWING, APPROVED, PUBLISHED
    platforms: List[str] = Field(default_factory=lambda: ["youtube", "instagram"])

class CalendarConfig(BaseModel):
    strict_mapping: bool = False
    domain_schedule: dict[int, Domain] = Field(default_factory=dict) # 0=Monday, 6=Sunday
    # If strict_mapping is false, we just schedule sequentially (1 per day) ignoring specific days.
