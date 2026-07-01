from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import time

class APIRequest(BaseModel):
    path: str
    method: str
    headers: Dict[str, str] = Field(default_factory=dict)
    body: Dict[str, Any] = Field(default_factory=dict)
    query_params: Dict[str, str] = Field(default_factory=dict)

class APIResponse(BaseModel):
    status_code: int
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    headers: Dict[str, str] = Field(default_factory=dict)

class WebhookConfig(BaseModel):
    url: str
    secret: str
    events_subscribed: List[str]

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    has_more: bool

class Subscription(BaseModel):
    connection_id: str
    channel: str
    tenant_id: str
