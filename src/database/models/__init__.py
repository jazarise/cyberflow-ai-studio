from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

class LessonModel(BaseModel):
    lesson_id: str
    topic: str
    category: str
    difficulty: Optional[str] = None
    curriculum_position: Optional[int] = None
    generated_date: Optional[str] = None
    published_date: Optional[str] = None
    status: str

class JobModel(BaseModel):
    job_id: str
    lesson_id: str
    current_state: str
    retry_count: int = 0
    queue_position: Optional[str] = None
    start_time: Optional[str] = None
    finish_time: Optional[str] = None
    execution_duration: Optional[int] = None
    assigned_platforms: Optional[str] = None

class ContentModel(BaseModel):
    id: Optional[int] = None
    lesson_id: str
    script: Optional[str] = None
    storyboard: Optional[str] = None
    subtitle_file: Optional[str] = None
    metadata: Optional[str] = None
    thumbnail_path: Optional[str] = None
    video_path: Optional[str] = None
    prompt_version: Optional[str] = None
    created_at: str

class PublishingHistoryModel(BaseModel):
    id: Optional[int] = None
    lesson_id: str
    platform: str
    upload_status: str
    publish_time: Optional[str] = None
    video_url: Optional[str] = None
    response_code: Optional[int] = None
    error_message: Optional[str] = None
    retry_count: int = 0

class AnalyticsMetrics(BaseModel):
    total_videos_generated: int
    total_published: int
    success_rate: float
    failure_counts: dict
