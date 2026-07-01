import os
import yaml
import logging
import copy
from typing import Dict, Any
from .models import BrandConfig

logger = logging.getLogger(__name__)

class BrandManager:
    def __init__(self, brands_dir: str = "brands"):
        self.brands_dir = brands_dir
        self.base_config: Dict[str, Any] = {}
        self.brands: Dict[str, BrandConfig] = {}
        
    def _deep_merge(self, base: dict, override: dict) -> dict:
        """Recursively merges override dict into base dict."""
        merged = copy.deepcopy(base)
        for key, value in override.items():
            if isinstance(value, dict) and key in merged and isinstance(merged[key], dict):
                merged[key] = self._deep_merge(merged[key], value)
            else:
                merged[key] = copy.deepcopy(value)
        return merged

    def load_brands(self):
        self.brands.clear()
        
        base_path = os.path.join(self.brands_dir, "_base", "settings.yaml")
        if os.path.exists(base_path):
            with open(base_path, 'r') as f:
                self.base_config = yaml.safe_load(f) or {}
        else:
            logger.warning("No _base/settings.yaml found. Using empty defaults.")
            self.base_config = {}
            
        for brand_id in os.listdir(self.brands_dir):
            if brand_id == "_base":
                continue
                
            brand_path = os.path.join(self.brands_dir, brand_id, "settings.yaml")
            if os.path.exists(brand_path):
                try:
                    with open(brand_path, 'r') as f:
                        brand_overrides = yaml.safe_load(f) or {}
                        
                    merged_raw = self._deep_merge(self.base_config, brand_overrides)
                    merged_raw["brand_id"] = brand_id
                    
                    config = BrandConfig(**merged_raw)
                    self.brands[brand_id] = config
                except Exception as e:
                    logger.error(f"Failed to load brand '{brand_id}': {e}")
                    
        logger.info(f"Loaded {len(self.brands)} brands.")
        
    def get_brand(self, brand_id: str) -> BrandConfig:
        return self.brands.get(brand_id)
