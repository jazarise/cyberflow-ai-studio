from typing import List
from .models import Asset, AssetSearchQuery

class AssetSearchEngine:
    def __init__(self):
        pass

    def search(self, query: AssetSearchQuery, assets: List[Asset]) -> List[Asset]:
        results = []
        
        for asset in assets:
            if query.asset_types and asset.asset_type not in query.asset_types:
                continue
                
            if query.tags:
                if not any(tag in asset.tags for tag in query.tags):
                    continue
                    
            if query.uploader:
                active_version = next((v for v in asset.versions if v.version == asset.active_version), None)
                if not active_version or active_version.uploader != query.uploader:
                    continue
                    
            if query.keyword:
                kw = query.keyword.lower()
                if kw not in asset.filename.lower() and not any(kw in tag.lower() for tag in asset.tags):
                    continue
                    
            results.append(asset)
            
        return results
