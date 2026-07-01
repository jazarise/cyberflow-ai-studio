import logging
from typing import Optional
from .providers import BaseSecretProvider, EnvSecretProvider

logger = logging.getLogger(__name__)

class SecretsManager:
    """Central abstraction for fetching API keys and passwords."""
    def __init__(self, provider: Optional[BaseSecretProvider] = None):
        # Default to the local Env provider for the MVP
        self.provider = provider or EnvSecretProvider()
        self._cache = {}

    def get_secret(self, key: str) -> Optional[str]:
        if key in self._cache:
            return self._cache[key]
            
        logger.info(f"Fetching secret: {key}")
        val = self.provider.get_secret(key)
        
        if val:
            self._cache[key] = val
            
        return val

    def invalidate_cache(self, key: str):
        if key in self._cache:
            del self._cache[key]
