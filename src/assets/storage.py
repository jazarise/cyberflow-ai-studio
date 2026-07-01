import json
import os
import shutil
from abc import ABC, abstractmethod
from typing import Optional, List
from .models import Asset, AssetVersion

class BaseStorageProvider(ABC):
    @abstractmethod
    def save_file(self, asset_id: str, version_num: int, source_path: str) -> str:
        pass

    @abstractmethod
    def save_metadata(self, asset: Asset):
        pass

    @abstractmethod
    def load_metadata(self, asset_id: str) -> Optional[Asset]:
        pass

    @abstractmethod
    def list_all_metadata(self) -> List[Asset]:
        pass

class LocalStorageProvider(BaseStorageProvider):
    def __init__(self, base_dir: str = "data/storage/assets"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.meta_dir = os.path.join(self.base_dir, "_metadata")
        os.makedirs(self.meta_dir, exist_ok=True)

    def save_file(self, asset_id: str, version_num: int, source_path: str) -> str:
        asset_dir = os.path.join(self.base_dir, asset_id)
        os.makedirs(asset_dir, exist_ok=True)
        
        ext = os.path.splitext(source_path)[1]
        dest_path = os.path.join(asset_dir, f"v{version_num}{ext}")
        shutil.copy2(source_path, dest_path)
        return dest_path

    def save_metadata(self, asset: Asset):
        file_path = os.path.join(self.meta_dir, f"{asset.asset_id}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(asset.model_dump(), f, default=str, indent=2)

    def load_metadata(self, asset_id: str) -> Optional[Asset]:
        file_path = os.path.join(self.meta_dir, f"{asset_id}.json")
        if not os.path.exists(file_path):
            return None
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return Asset(**data)
            
    def list_all_metadata(self) -> List[Asset]:
        assets = []
        for filename in os.listdir(self.meta_dir):
            if filename.endswith(".json"):
                asset_id = filename[:-5]
                asset = self.load_metadata(asset_id)
                if asset:
                    assets.append(asset)
        return assets
