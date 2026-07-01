import importlib
import logging
from typing import Dict, Type
from .provider import BaseVoiceProvider

logger = logging.getLogger(__name__)

class VoiceProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, BaseVoiceProvider] = {}
        self._load_providers()

    def _load_providers(self):
        # In a real system, we might dynamically discover these.
        # For this MVP, we explicitly list the known providers.
        providers = [
            ("google", "src.voice.providers.google.GoogleProvider"),
            ("elevenlabs", "src.voice.providers.elevenlabs.ElevenLabsProvider"),
            ("azure", "src.voice.providers.azure.AzureProvider"),
            ("openai", "src.voice.providers.openai.OpenAIProvider"),
            ("local", "src.voice.providers.local.LocalProvider"),
        ]
        
        for name, class_path in providers:
            try:
                module_name, class_name = class_path.rsplit(".", 1)
                module = importlib.import_module(module_name)
                provider_class = getattr(module, class_name)
                # Initialize with empty config for now
                self._providers[name] = provider_class()
                logger.info(f"Loaded voice provider: {name}")
            except Exception as e:
                logger.warning(f"Could not load voice provider {name}: {e}")

    def get_provider(self, name: str) -> BaseVoiceProvider:
        provider_name = name.lower()
        if provider_name not in self._providers:
            raise ValueError(f"Voice provider '{name}' not found in registry. Supported: {list(self._providers.keys())}")
        return self._providers[provider_name]
