import logging
from typing import Dict, Any, Optional

from .storage import PromptStorage
from .versioning import VersionControl
from .templates import TemplateEngine
from .validator import PromptValidator
from .differ import PromptDiffer
from .approval import ApprovalWorkflow
from .deployment import DeploymentManager
from .rollback import RollbackManager

logger = logging.getLogger(__name__)

class PromptOpsManager:
    """Facade for all PromptOps interactions."""
    def __init__(self):
        self.storage = PromptStorage()
        self.versioning = VersionControl(self.storage)
        self.template_engine = TemplateEngine()
        self.validator = PromptValidator()
        self.differ = PromptDiffer()
        self.approval = ApprovalWorkflow(self.storage)
        self.deployment = DeploymentManager(self.storage)
        self.rollback = RollbackManager(self.storage)

    def get_active_prompt(self, prompt_id: str, variables: Dict[str, Any] = None) -> str:
        """Fetch and render the currently deployed prompt."""
        deployment = self.storage.load_deployment(prompt_id)
        if not deployment:
            raise ValueError(f"No active deployment for {prompt_id}")
            
        version = self.storage.load_version(prompt_id, deployment.active_version)
        if not version:
            raise ValueError(f"Deployed version {deployment.active_version} missing for {prompt_id}")
            
        if variables:
            return self.template_engine.render(version.content, variables)
        return version.content
