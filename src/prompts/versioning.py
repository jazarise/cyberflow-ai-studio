import logging
from typing import Optional, List
from .models import PromptVersion
from .storage import PromptStorage
from .events import prompt_events, PromptEvent, PromptEventType

logger = logging.getLogger(__name__)

class VersionControl:
    def __init__(self, storage: PromptStorage):
        self.storage = storage

    def create_new_version(self, prompt_id: str, content: str, owner: str, 
                           category: str, change_summary: str, models: List[str] = None) -> PromptVersion:
        latest_num = self.storage.get_latest_version_num(prompt_id)
        new_version_num = latest_num + 1
        
        models = models or ["openai"]
        
        new_version = PromptVersion(
            prompt_id=prompt_id,
            version=new_version_num,
            content=content,
            owner=owner,
            status="Draft",
            models=models,
            category=category,
            change_summary=change_summary
        )
        
        self.storage.save_version(new_version)
        
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_CREATED,
            prompt_id=prompt_id,
            version=new_version_num,
            payload={"owner": owner}
        ))
        
        return new_version
