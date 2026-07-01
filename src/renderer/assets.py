import os
from PIL import Image
import logging
from typing import Dict

logger = logging.getLogger(__name__)

class AssetLoader:
    def __init__(self, base_dir: str = "assets"):
        self.base_dir = base_dir
        self._cache: Dict[str, Image.Image] = {}

    def get_asset(self, asset_ref: str) -> Image.Image:
        if asset_ref in self._cache:
            return self._cache[asset_ref]
            
        # Try to find the asset
        # MVP: search for common extensions
        extensions = [".png", ".jpg", ".jpeg", ".svg"]
        filepath = None
        for ext in extensions:
            potential_path = os.path.join(self.base_dir, f"{asset_ref}{ext}")
            if os.path.exists(potential_path):
                filepath = potential_path
                break
                
        if filepath:
            try:
                img = Image.open(filepath).convert("RGBA")
                self._cache[asset_ref] = img
                return img
            except Exception as e:
                logger.error(f"Failed to load asset {filepath}: {e}")
                
        logger.warning(f"Asset {asset_ref} not found. Generating placeholder.")
        # Placeholder
        img = Image.new("RGBA", (200, 200), (255, 0, 0, 128))
        self._cache[asset_ref] = img
        return img
