import json
import os
import logging
from typing import Optional, List
from .models import PromptVersion, PromptDeployment

logger = logging.getLogger(__name__)

class PromptStorage:
    def __init__(self, base_dir: str = "data/storage/prompts"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.deployments_file = os.path.join(self.base_dir, "active_deployments.json")
        if not os.path.exists(self.deployments_file):
            with open(self.deployments_file, 'w') as f:
                json.dump({}, f)

    def save_version(self, version: PromptVersion):
        prompt_dir = os.path.join(self.base_dir, version.prompt_id)
        os.makedirs(prompt_dir, exist_ok=True)
        
        file_path = os.path.join(prompt_dir, f"v{version.version}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(version.model_dump(), f, default=str, indent=2)
            
        logger.info(f"Saved prompt {version.prompt_id} version {version.version}")

    def load_version(self, prompt_id: str, version_num: int) -> Optional[PromptVersion]:
        file_path = os.path.join(self.base_dir, prompt_id, f"v{version_num}.json")
        if not os.path.exists(file_path):
            return None
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return PromptVersion(**data)

    def get_latest_version_num(self, prompt_id: str) -> int:
        prompt_dir = os.path.join(self.base_dir, prompt_id)
        if not os.path.exists(prompt_dir):
            return 0
            
        files = [f for f in os.listdir(prompt_dir) if f.startswith('v') and f.endswith('.json')]
        if not files:
            return 0
            
        versions = [int(f[1:-5]) for f in files]
        return max(versions)

    def save_deployment(self, deployment: PromptDeployment):
        with open(self.deployments_file, 'r', encoding='utf-8') as f:
            deployments = json.load(f)
            
        deployments[deployment.prompt_id] = deployment.model_dump()
        
        with open(self.deployments_file, 'w', encoding='utf-8') as f:
            json.dump(deployments, f, default=str, indent=2)
            
        logger.info(f"Saved active deployment for {deployment.prompt_id} to v{deployment.active_version}")

    def load_deployment(self, prompt_id: str) -> Optional[PromptDeployment]:
        with open(self.deployments_file, 'r', encoding='utf-8') as f:
            deployments = json.load(f)
            
        if prompt_id in deployments:
            return PromptDeployment(**deployments[prompt_id])
        return None
