from .models import Asset, AssetVersion, AssetMetadata
import hashlib
from datetime import datetime

class VersionManager:
    def __init__(self):
        pass

    def create_version(self, asset: Asset, source_path: str, uploader: str, reason: str, metadata: AssetMetadata) -> AssetVersion:
        # Calculate checksum
        hasher = hashlib.md5()
        with open(source_path, 'rb') as f:
            buf = f.read(65536)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(65536)
        checksum = hasher.hexdigest()
        
        next_version_num = len(asset.versions) + 1
        
        version = AssetVersion(
            version=next_version_num,
            uploader=uploader,
            timestamp=datetime.utcnow(),
            checksum=checksum,
            change_reason=reason,
            metadata=metadata
        )
        
        asset.versions.append(version)
        asset.active_version = next_version_num
        return version
