import logging
import os
import uuid
from typing import List, Optional

from .models import Asset, AssetType, AssetSearchQuery
from .storage import LocalStorageProvider
from .versions import VersionManager
from .validator import AssetValidator
from .metadata import MetadataExtractor
from .tagger import AutoTagger
from .search import AssetSearchEngine
from .events import asset_events, AssetEvent, AssetEventType

logger = logging.getLogger(__name__)

class DAMManager:
    """Facade for the Digital Asset Management Engine."""
    def __init__(self):
        # We inject the Local provider for MVP. Cloud plugins can be swapped here later.
        self.storage = LocalStorageProvider()
        self.versions = VersionManager()
        self.validator = AssetValidator()
        self.metadata = MetadataExtractor()
        self.tagger = AutoTagger()
        self.search_engine = AssetSearchEngine()

    def upload_asset(self, source_path: str, asset_type: AssetType, uploader: str, 
                     reason: str = "Initial upload", asset_id: Optional[str] = None) -> Optional[Asset]:
        logger.info(f"Uploading asset from {source_path}")
        
        is_new = False
        if not asset_id:
            asset_id = str(uuid.uuid4())
            is_new = True
            
        # 1. Validate
        if not self.validator.validate(asset_id, asset_type, source_path):
            return None
            
        # 2. Load or Create Asset Model
        if is_new:
            asset = Asset(
                asset_id=asset_id,
                asset_type=asset_type,
                filename=os.path.basename(source_path)
            )
        else:
            asset = self.storage.load_metadata(asset_id)
            if not asset:
                raise ValueError(f"Asset {asset_id} not found for update.")
                
        # 3. Extract Metadata
        meta = self.metadata.extract(source_path, asset_type)
        
        # 4. Versioning
        version = self.versions.create_version(asset, source_path, uploader, reason, meta)
        
        # 5. Tagging
        self.tagger.generate_tags(asset)
        
        # 6. Storage
        self.storage.save_file(asset.asset_id, version.version, source_path)
        self.storage.save_metadata(asset)
        
        # 7. Final Event
        asset_events.emit(AssetEvent(
            event_type=AssetEventType.ASSET_READY,
            asset_id=asset.asset_id,
            payload={"version": version.version}
        ))
        
        logger.info(f"Asset {asset_id} uploaded successfully as v{version.version}")
        return asset

    def search_assets(self, query: AssetSearchQuery) -> List[Asset]:
        all_assets = self.storage.list_all_metadata()
        return self.search_engine.search(query, all_assets)
