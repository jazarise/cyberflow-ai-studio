from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional

class JobState(str, Enum):
    GENERATING = "Generating"
    RENDERING = "Rendering"
    WAITING_REVIEW = "Waiting Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PUBLISHING = "Publishing"
    PUBLISHED = "Published"

class ReviewPackage(BaseModel):
    lesson_id: str
    lesson_name: str
    video_path: str
    thumbnail_path: str
    metadata_json_path: str
    scheduled_publish_time: Optional[str] = None
