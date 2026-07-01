import os
import yaml
import logging
import copy
from typing import List, Optional
from .models import OptimizationVersion, OptimizationRule

logger = logging.getLogger(__name__)

class VersionManager:
    def __init__(self, history_dir: str = "data/learning/history"):
        self.history_dir = history_dir
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
            
    def commit(self, rules: List[OptimizationRule], baseline: dict) -> OptimizationVersion:
        version_num = len(os.listdir(self.history_dir)) + 1
        ver_str = f"1.{version_num}"
        
        version = OptimizationVersion(
            version=ver_str,
            timestamp=str(datetime.now()),
            rules=rules,
            metrics_baseline=baseline
        )
        
        filepath = os.path.join(self.history_dir, f"v{ver_str}.yaml")
        with open(filepath, 'w') as f:
            yaml.safe_dump(version.model_dump(mode='json'), f)
            
        logger.info(f"Committed learning rules version {ver_str}")
        return version
        
    def rollback(self, target_version: str) -> Optional[OptimizationVersion]:
        filepath = os.path.join(self.history_dir, f"v{target_version}.yaml")
        if not os.path.exists(filepath):
            logger.error(f"Cannot rollback: version {target_version} not found.")
            return None
            
        with open(filepath, 'r') as f:
            data = yaml.safe_load(f)
            return OptimizationVersion(**data)
            
# Helper import for datetime
from datetime import datetime
