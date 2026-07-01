from enum import Enum
from pydantic import BaseModel
from typing import Dict, Any, Optional

class PromptEventType(str, Enum):
    PROMPT_CREATED = "PROMPT_CREATED"
    PROMPT_VALIDATED = "PROMPT_VALIDATED"
    PROMPT_VALIDATION_FAILED = "PROMPT_VALIDATION_FAILED"
    PROMPT_REVIEW_REQUESTED = "PROMPT_REVIEW_REQUESTED"
    PROMPT_APPROVED = "PROMPT_APPROVED"
    PROMPT_REJECTED = "PROMPT_REJECTED"
    PROMPT_DEPLOYED = "PROMPT_DEPLOYED"
    PROMPT_DEPLOY_FAILED = "PROMPT_DEPLOY_FAILED"
    PROMPT_ROLLED_BACK = "PROMPT_ROLLED_BACK"

class PromptEvent(BaseModel):
    event_type: PromptEventType
    prompt_id: str
    version: int
    payload: Dict[str, Any] = {}

class PromptEventBus:
    def __init__(self):
        self.subscribers = {}

    def subscribe(self, event_type: PromptEventType, handler):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)

    def emit(self, event: PromptEvent):
        handlers = self.subscribers.get(event.event_type, [])
        for handler in handlers:
            handler(event)

prompt_events = PromptEventBus()
