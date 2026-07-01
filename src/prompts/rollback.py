import logging
from .models import PromptDeployment
from .storage import PromptStorage
from .events import prompt_events, PromptEvent, PromptEventType

logger = logging.getLogger(__name__)

class RollbackManager:
    def __init__(self, storage: PromptStorage):
        self.storage = storage

    def rollback(self, prompt_id: str, target_version_num: int, rollbacker: str) -> PromptDeployment:
        # Verify target exists
        target_version = self.storage.load_version(prompt_id, target_version_num)
        if not target_version:
            raise ValueError(f"Version {target_version_num} does not exist for {prompt_id}")
            
        deployment = PromptDeployment(
            prompt_id=prompt_id,
            active_version=target_version_num,
            deployed_by=f"{rollbacker} (Rollback)"
        )
        
        self.storage.save_deployment(deployment)
        
        # Update target version status to reflect it's back in prod
        target_version.status = "Production"
        self.storage.save_version(target_version)
        
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_ROLLED_BACK,
            prompt_id=prompt_id,
            version=target_version_num,
            payload={"rollbacker": rollbacker}
        ))
        
        return deployment
