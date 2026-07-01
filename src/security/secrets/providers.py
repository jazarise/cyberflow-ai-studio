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
        # For the MVP, we just mock grabbing a token
        if key == "GEMINI_API_KEY":
            return "AIzaSy_MOCK_GEMINI_KEY_39x22_V"
        elif key == "OPENAI_API_KEY":
            return "sk-MOCK_OPENAI_KEY_88fL2"
        return os.environ.get(key)
