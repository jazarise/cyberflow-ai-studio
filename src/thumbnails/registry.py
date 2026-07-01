import importlib
import logging
from typing import Dict
from .generator import BaseThumbnailProvider

logger = logging.getLogger(__name__)

class ThumbnailProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, BaseThumbnailProvider] = {}
        self._load_providers()

    def _load_providers(self):
        providers = [
            ("gemini", "src.thumbnails.providers.gemini.GeminiProvider"),
            ("openai", "src.thumbnails.providers.openai.OpenAIProvider"),
            ("local", "src.thumbnails.providers.local.LocalProvider"),
            ("template", "src.thumbnails.providers.template.TemplateProvider"),
        ]
        
        for name, class_path in providers:
            try:
                module_name, class_name = class_path.rsplit(".", 1)
                module = importlib.import_module(module_name)
                provider_class = getattr(module, class_name)
                self._providers[name] = provider_class()
                logger.info(f"Loaded thumbnail provider: {name}")
            except Exception as e:
                logger.warning(f"Could not load thumbnail provider {name}: {e}")

    def get_provider(self, name: str) -> BaseThumbnailProvider:
        provider_name = name.lower()
        if provider_name not in self._providers:
            raise ValueError(f"Provider '{name}' not found. Supported: {list(self._providers.keys())}")
        return self._providers[provider_name]
