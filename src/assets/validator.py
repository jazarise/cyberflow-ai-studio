import os
import logging
from .models import AssetType
from .events import asset_events, AssetEvent, AssetEventType

logger = logging.getLogger(__name__)

class AssetValidator:
    def __init__(self):
        self.allowed_extensions = {
            AssetType.IMAGE: ['.png', '.jpg', '.jpeg', '.svg'],
            AssetType.VIDEO: ['.mp4', '.mov', '.avi'],
            AssetType.AUDIO: ['.mp3', '.wav', '.aac'],
            AssetType.FONT: ['.ttf', '.otf', '.woff'],
            AssetType.TEMPLATE: ['.json', '.yaml', '.xml'],
            AssetType.AI_ASSET: ['.json', '.png', '.mp4']
        }
        self.max_size_mb = 100 # 100 MB max for MVP

    def validate(self, asset_id: str, asset_type: AssetType, source_path: str) -> bool:
        logger.info(f"Validating asset {asset_id}")
        
        if not os.path.exists(source_path):
            self._fail(asset_id, "File does not exist.")
            return False
            
        ext = os.path.splitext(source_path)[1].lower()
        if ext not in self.allowed_extensions.get(asset_type, []):
            self._fail(asset_id, f"Extension {ext} not allowed for type {asset_type}")
            return False
            
        size_mb = os.path.getsize(source_path) / (1024 * 1024)
        if size_mb > self.max_size_mb:
            self._fail(asset_id, f"File size {size_mb:.2f}MB exceeds limit of {self.max_size_mb}MB")
            return False
            
        asset_events.emit(AssetEvent(
            event_type=AssetEventType.ASSET_VALIDATED,
            asset_id=asset_id
        ))
        return True

    def _fail(self, asset_id: str, reason: str):
        logger.warning(f"Validation failed for {asset_id}: {reason}")
        asset_events.emit(AssetEvent(
            event_type=AssetEventType.ASSET_VALIDATION_FAILED,
            asset_id=asset_id,
            payload={"reason": reason}
        ))
