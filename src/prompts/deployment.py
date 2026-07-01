import logging
from .models import PromptVersion, PromptDeployment
from .storage import PromptStorage
from .events import prompt_events, PromptEvent, PromptEventType

logger = logging.getLogger(__name__)

class DeploymentManager:
    def __init__(self, storage: PromptStorage):
        self.storage = storage

    def deploy(self, version: PromptVersion, deployer: str) -> PromptDeployment:
        if version.status != "Approved":
            raise ValueError("Only Approved prompts can be deployed.")
            
        deployment = PromptDeployment(
            prompt_id=version.prompt_id,
            active_version=version.version,
            deployed_by=deployer
        )
        
        self.storage.save_deployment(deployment)
        
        version.status = "Production"
        self.storage.save_version(version)
        
        # We might want to archive the old production version here, but we can do that lazily
        
        prompt_events.emit(PromptEvent(
            event_type=PromptEventType.PROMPT_DEPLOYED,
            prompt_id=version.prompt_id,
            version=version.version,
            payload={"deployer": deployer}
        ))
        
        return deployment
