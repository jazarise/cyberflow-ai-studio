import os
from typing import Dict, List
from .models import VisualAsset
import logging

logger = logging.getLogger(__name__)

class AssetManager:
    def __init__(self, base_dir: str = "assets"):
        self.base_dir = base_dir
        self.assets: Dict[str, VisualAsset] = {}
        
    def scan_assets(self):
        self.assets.clear()
        if not os.path.exists(self.base_dir):
            logger.warning(f"Assets directory '{self.base_dir}' not found.")
            return
            
        for root, dirs, files in os.walk(self.base_dir):
            for file in files:
                filepath = os.path.join(root, file)
                rel_path = os.path.relpath(filepath, self.base_dir)
                parts = rel_path.split(os.sep)
                
                category = parts[0] if len(parts) > 1 else "misc"
                filename, ext = os.path.splitext(file)
                
                # Implicit tagging based on path and filename
                tags = [category.lower()]
                for part in parts[1:-1]:
                    tags.append(part.lower())
                tags.extend(filename.lower().split('_'))
                
                asset_id = f"{category}_{filename}".lower().replace(' ', '_')
                
                asset = VisualAsset(
                    id=asset_id,
                    filepath=filepath,
                    category=category,
                    tags=list(set(tags)),
                    format=ext.lstrip('.')
                )
                self.assets[asset.id] = asset
                
        logger.info(f"Scanned {len(self.assets)} visual assets.")
        
    def get_asset(self, asset_id: str) -> VisualAsset:
        return self.assets.get(asset_id)
