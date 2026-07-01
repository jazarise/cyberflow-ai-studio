import os
import yaml
import logging
from typing import List, Dict
from .models import KnowledgeEntry
from .validator import KnowledgeValidator
from .versioning import VersionEngine
from .config import KnowledgeConfig

logger = logging.getLogger(__name__)

class IngestionEngine:
    def __init__(self, config: KnowledgeConfig):
        self.config = config

    def load_all(self) -> List[KnowledgeEntry]:
        entries = []
        if not os.path.exists(self.config.base_dir):
            logger.warning(f"Knowledge base directory '{self.config.base_dir}' does not exist.")
            return entries
            
        for root, _, files in os.walk(self.config.base_dir):
            for file in files:
                if file.endswith(".yaml"):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            data = yaml.safe_load(f)
                            if KnowledgeValidator.validate_raw_data(data, filepath):
                                entry = KnowledgeEntry(**data)
                                VersionEngine.log_version(entry)
                                entries.append(entry)
                    except Exception as e:
                        logger.error(f"Failed to load {filepath}: {e}")
                        
        logger.info(f"Ingested {len(entries)} knowledge entries.")
        return entries
