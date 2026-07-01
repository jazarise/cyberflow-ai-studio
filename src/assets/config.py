import os
from pydantic import BaseModel

class AssetConfig(BaseModel):
    base_dir: str = "assets"
    registry_file: str = "registry.json"
    
    @property
    def registry_path(self) -> str:
        return os.path.join(self.base_dir, self.registry_file)

global_asset_config = AssetConfig()
