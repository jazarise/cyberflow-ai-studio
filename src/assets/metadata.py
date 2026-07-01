import os
import mimetypes
from .models import AssetMetadata, AssetType

class MetadataExtractor:
    def __init__(self):
        pass

    def extract(self, source_path: str, asset_type: AssetType) -> AssetMetadata:
        """Lightweight metadata extractor for MVP."""
        size = os.path.getsize(source_path)
        ext = os.path.splitext(source_path)[1].lower()
        mime = mimetypes.guess_type(source_path)[0] or "application/octet-stream"
        
        meta = AssetMetadata(
            file_size_bytes=size,
            mime_type=mime,
            extension=ext
        )
        
        # Mocking deep extraction for MVP (would use ffprobe/Pillow in prod)
        if asset_type == AssetType.IMAGE:
            meta.width = 1920
            meta.height = 1080
        elif asset_type == AssetType.VIDEO:
            meta.duration_seconds = 60.0
            meta.width = 1920
            meta.height = 1080
            
        return meta
