from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime, timezone

class Priority(int, Enum):
    HIGH = 10
    NORMAL = 5
    LOW = 1

class QueueType(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    REVIEW = "review"
    PUBLISHING = "publishing"
    COMPLETED = "completed"
    FAILED = "failed"

class RetryPolicy(BaseModel):
    max_retries: int = 3
    base_delay_seconds: int = 5
    exponential_backoff: bool = True

class QueueJob(BaseModel):
    job_id: str
    lesson_id: str
    queue_type: QueueType = QueueType.PENDING
    priority: Priority = Priority.NORMAL
    retry_count: int = 0
    next_retry_at: Optional[datetime] = None
    locked_at: Optional[datetime] = None
    locked_by: Optional[str] = None
    last_error: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: Dict[str, Any] = Field(default_factory=dict)
