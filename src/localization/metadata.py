from typing import Dict, Any
from .models import LocalizedScript
import logging

logger = logging.getLogger(__name__)

class MetadataLocalizer:
    def __init__(self, provider):
        self.provider = provider

    def localize_metadata(self, localized_script: LocalizedScript) -> Dict[str, Any]:
        """
        Generates localized YouTube/Instagram metadata (descriptions, tags).
        """
        logger.info(f"Localizing metadata for {localized_script.language_code}")
        
        base_desc = "Learn about our topic today! Don't forget to subscribe."
        translated_desc = self.provider.translate(base_desc, localized_script.language_code)
        
        tags = [f"#{k.replace(' ', '')}" for k in localized_script.keywords]
        
        return {
            "title": localized_script.title,
            "description": f"{translated_desc}\n\n{localized_script.hook}",
            "tags": tags
        }
