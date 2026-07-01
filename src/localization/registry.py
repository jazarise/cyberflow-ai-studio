import importlib
import logging
from typing import Dict
from .translator import BaseTranslationProvider

logger = logging.getLogger(__name__)

class TranslationProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, BaseTranslationProvider] = {}
        self._load_providers()

    def _load_providers(self):
        providers = [
            ("gemini", "src.localization.providers.gemini.GeminiProvider"),
            ("openai", "src.localization.providers.openai.OpenAIProvider"),
            ("deepl", "src.localization.providers.deepl.DeepLProvider"),
            ("google_translate", "src.localization.providers.google_translate.GoogleTranslateProvider"),
            ("local", "src.localization.providers.local.LocalProvider"),
        ]
        
        for name, class_path in providers:
            try:
                module_name, class_name = class_path.rsplit(".", 1)
                module = importlib.import_module(module_name)
                provider_class = getattr(module, class_name)
                self._providers[name] = provider_class()
                logger.info(f"Loaded translation provider: {name}")
            except Exception as e:
                logger.warning(f"Could not load translation provider {name}: {e}")

    def get_provider(self, name: str) -> BaseTranslationProvider:
        provider_name = name.lower()
        if provider_name not in self._providers:
            raise ValueError(f"Provider '{name}' not found. Supported: {list(self._providers.keys())}")
        return self._providers[provider_name]
