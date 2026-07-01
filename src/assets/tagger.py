from typing import List
from .models import Asset
from .events import asset_events, AssetEvent, AssetEventType

class AutoTagger:
    def __init__(self):
        # Mocking AI Vision / Audio analysis based on filename
        self.keyword_map = {
            "network": ["networking", "router", "diagram", "blue"],
            "logo": ["brand", "official", "transparent"],
            "intro": ["video", "opening", "animation"],
            "background": ["dark", "ambient", "texture"]
        }

    def generate_tags(self, asset: Asset) -> List[str]:
        tags = set(asset.tags)
        
        filename_lower = asset.filename.lower()
        for key, generated_tags in self.keyword_map.items():
            if key in filename_lower:
                tags.update(generated_tags)
                
        asset.tags = list(tags)
        
        asset_events.emit(AssetEvent(
            event_type=AssetEventType.ASSET_TAGGED,
            asset_id=asset.asset_id,
            payload={"tags": asset.tags}
        ))
        
        return asset.tags
