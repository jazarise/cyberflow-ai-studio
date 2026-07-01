import hashlib
import json
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ThumbnailCache:
    def __init__(self, cache_dir: str = "data/cache/thumbnails"):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)

    def _generate_key(self, script: Dict[str, Any]) -> str:
        data_str = json.dumps(script, sort_keys=True)
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

    def get(self, script: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        key = self._generate_key(script)
        meta_path = os.path.join(self.cache_dir, f"{key}.json")
        if os.path.exists(meta_path):
            try:
                with open(meta_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read thumbnail cache {key}: {e}")
        return None

    def set(self, script: Dict[str, Any], metadata: Dict[str, Any]):
        key = self._generate_key(script)
        meta_path = os.path.join(self.cache_dir, f"{key}.json")
        try:
            with open(meta_path, 'w') as f:
                json.dump(metadata, f)
            logger.info(f"Thumbnail cached with key {key}")
        except Exception as e:
            logger.error(f"Failed to write thumbnail cache for {key}: {e}")
