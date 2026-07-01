import logging
from .registry import ThumbnailProviderRegistry
from .models import ThumbnailConcept, ThumbnailLayout

logger = logging.getLogger(__name__)

class AIGenerator:
    def __init__(self):
        self.registry = ThumbnailProviderRegistry()

    def generate(self, provider_name: str, concept: ThumbnailConcept, layout: ThumbnailLayout, output_path: str) -> str:
        try:
            provider = self.registry.get_provider(provider_name)
            return provider.generate_image(concept, layout, output_path)
        except Exception as e:
            logger.error(f"AI generation failed with {provider_name}: {e}. Falling back to template.")
            # Fallback
            provider = self.registry.get_provider("template")
            return provider.generate_image(concept, layout, output_path)
