from typing import List, Optional
from .models import VisualAsset
from .asset_manager import AssetManager

class AssetSelector:
    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager

    def find_best_asset(self, keywords: List[str], category: str = None) -> Optional[VisualAsset]:
        best_match = None
        highest_score = 0
        
        query_set = set(k.lower() for k in keywords)
        
        for asset in self.asset_manager.assets.values():
            if category and asset.category != category:
                continue
                
            score = len(query_set.intersection(set(asset.tags)))
            if score > highest_score:
                highest_score = score
                best_match = asset
                
        return best_match
