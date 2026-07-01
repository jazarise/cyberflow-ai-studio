import json
import os
import logging
from typing import Dict, Any, Optional
from .models import ExperimentRecord

logger = logging.getLogger(__name__)

class ExperimentStorage:
    def __init__(self, storage_dir: str = "data/storage/experiments"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def save(self, record: ExperimentRecord):
        path = os.path.join(self.storage_dir, f"{record.experiment_id}.json")
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(record.model_dump(), f, default=str)
        except Exception as e:
            logger.error(f"Failed to save experiment {record.experiment_id}: {e}")

    def load(self, experiment_id: str) -> Optional[ExperimentRecord]:
        path = os.path.join(self.storage_dir, f"{experiment_id}.json")
        if not os.path.exists(path):
            return None
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return ExperimentRecord(**data)
        except Exception as e:
            logger.error(f"Failed to load experiment {experiment_id}: {e}")
            return None
