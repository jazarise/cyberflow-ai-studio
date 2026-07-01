import json
import os
import logging
from typing import Dict, List
from .models import AssetMetadata, AssetRegistryModel
from .config import AssetConfig

logger = logging.getLogger(__name__)

class AssetLoader:
    def __init__(self, config: AssetConfig):
        self.config = config

    def load_registry(self) -> Dict[str, AssetMetadata]:
        """Loads and parses the registry.json into a dictionary of AssetMetadata."""
        path = self.config.registry_path
        if not os.path.exists(path):
            logger.warning(f"Asset registry not found at {path}. Returning empty registry.")
            return {}
            
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            registry_model = AssetRegistryModel(**data)
            return {asset.id: asset for asset in registry_model.assets}
        except Exception as e:
            logger.error(f"Failed to parse asset registry: {e}")
            raise
            
    def get_absolute_path(self, metadata: AssetMetadata) -> str:
        """Returns the absolute path to the asset file."""
        return os.path.abspath(os.path.join(self.config.base_dir, metadata.path))
