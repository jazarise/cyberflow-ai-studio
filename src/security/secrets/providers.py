import os
from abc import ABC, abstractmethod
from typing import Optional

class BaseSecretProvider(ABC):
    @abstractmethod
    def get_secret(self, key: str) -> Optional[str]:
        pass

class EnvSecretProvider(BaseSecretProvider):
    """Fallback local provider using environment variables."""
    def get_secret(self, key: str) -> Optional[str]:
        return os.environ.get(key)
