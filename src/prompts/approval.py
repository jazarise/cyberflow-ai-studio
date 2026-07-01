import logging
from .models import PromptVersion
from .storage import PromptStorage
from .events import prompt_events, PromptEvent, PromptEventType

logger = logging.getLogger(__name__)

class ApprovalWorkflow:
    def __init__(self, storage: PromptStorage):
        self.storage = storage

    def request_review(self, version: PromptVersion) -> PromptVersion:
        if version.status != "Draft":
            raise ValueError("Only Draft prompts can be submitted for review.")
            
        version.status = "Review"
        self.storage.save_version(version)
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_REVIEW_REQUESTED,
            prompt_id=version.prompt_id,
            version=version.version
        ))
        return version

    def approve(self, version: PromptVersion, reviewer: str) -> PromptVersion:
        if version.status != "Review":
            raise ValueError("Prompt must be in Review state to be approved.")
            
        version.status = "Approved"
        self.storage.save_version(version)
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_APPROVED,
            prompt_id=version.prompt_id,
            version=version.version,
            payload={"reviewer": reviewer}
        ))
        return version
        
    def reject(self, version: PromptVersion, reviewer: str, reason: str) -> PromptVersion:
        if version.status != "Review":
            raise ValueError("Prompt must be in Review state to be rejected.")
            
        version.status = "Draft"
        self.storage.save_version(version)
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_REJECTED,
            prompt_id=version.prompt_id,
            version=version.version,
            payload={"reviewer": reviewer, "reason": reason}
        ))
        return version
