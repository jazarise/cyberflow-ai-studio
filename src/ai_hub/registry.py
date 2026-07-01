import logging
from typing import Dict, List, Optional
from src.ai_hub.models import ModelMetadata
from src.ai_hub.providers.base import BaseProvider
from src.ai_hub.providers.openai import OpenAIProvider
from src.ai_hub.providers.gemini import GeminiProvider
from src.ai_hub.providers.ollama import OllamaProvider

logger = logging.getLogger(__name__)

class ModelRegistry:
    """Maintains a unified catalog of available models across all providers."""
    
    def __init__(self):
        self.providers: Dict[str, BaseProvider] = {}
        self.models: Dict[str, ModelMetadata] = {}
        self._initialize_default_providers()

    def _initialize_default_providers(self):
        self.register_provider(OpenAIProvider())
        self.register_provider(GeminiProvider())
        self.register_provider(OllamaProvider())

    def register_provider(self, provider: BaseProvider):
        self.providers[provider.name] = provider
        for model in provider.get_supported_models():
            self.models[model.model_id] = model
            logger.info(f"Registered model {model.model_id} from provider {provider.name}")

    def get_model(self, model_id: str) -> Optional[ModelMetadata]:
        return self.models.get(model_id)

    def get_all_models(self) -> List[ModelMetadata]:
        return list(self.models.values())

    def get_provider(self, provider_name: str) -> Optional[BaseProvider]:
        return self.providers.get(provider_name)
