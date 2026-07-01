from abc import ABC, abstractmethod
from typing import Dict, Any

class BasePlugin(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def initialize(self):
        """Called when the plugin is loaded."""
        pass
        
    def shutdown(self):
        """Called when the plugin is disabled or app closes."""
        pass

class BasePublisher(BasePlugin):
    @abstractmethod
    def publish(self, video_path: str, metadata: Dict[str, Any]) -> bool:
        pass

class BaseAIProvider(BasePlugin):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass
