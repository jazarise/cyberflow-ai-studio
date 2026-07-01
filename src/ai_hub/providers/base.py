from abc import ABC, abstractmethod
from typing import Dict, Any, List
from src.ai_hub.models import AIRequest, AIResponse, ModelMetadata

class BaseProvider(ABC):
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def get_supported_models(self) -> List[ModelMetadata]:
        """Returns the list of models this provider supports."""
        pass

    @abstractmethod
    def execute_request(self, model_id: str, request: AIRequest) -> AIResponse:
        """Executes the AI request and returns the response."""
        pass
