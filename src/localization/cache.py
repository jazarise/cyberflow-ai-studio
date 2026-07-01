import hashlib
import json
import os
import logging
from typing import Dict, Any, Optional
from .models import LocalizedScript

logger = logging.getLogger(__name__)

class LocalizationCache:
    def __init__(self, cache_dir: str = "data/cache/localization"):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)

    def _generate_key(self, script_data: Dict[str, Any], language: str) -> str:
        data_str = json.dumps(script_data, sort_keys=True) + language
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

    def get(self, script_data: Dict[str, Any], language: str) -> Optional[LocalizedScript]:
        key = self._generate_key(script_data, language)
        meta_path = os.path.join(self.cache_dir, f"{key}.json")
        if os.path.exists(meta_path):
            try:
                with open(meta_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return LocalizedScript(**data)
            except Exception as e:
                logger.warning(f"Failed to read localization cache {key}: {e}")
        return None

    def set(self, script_data: Dict[str, Any], language: str, localized_script: LocalizedScript):
        key = self._generate_key(script_data, language)
        meta_path = os.path.join(self.cache_dir, f"{key}.json")
        try:
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(localized_script.model_dump(), f, ensure_ascii=False)
            logger.info(f"Localization cached for {language} with key {key}")
        except Exception as e:
            logger.error(f"Failed to write localization cache for {key}: {e}")
