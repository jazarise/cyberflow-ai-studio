from typing import List
from .models import LanguageConfig
import logging

logger = logging.getLogger(__name__)

class LocalizationPlanner:
    def __init__(self):
        # Default config per prompt
        self.supported_languages = [
            LanguageConfig(language_code="en-US", name="English (US)", youtube_channel="CyberFlow English"),
            LanguageConfig(language_code="es-ES", name="Spanish", youtube_channel="CyberFlow Español"),
            LanguageConfig(language_code="hi-IN", name="Hindi", youtube_channel="CyberFlow Hindi")
        ]

    def plan_target_languages(self, requested_languages: List[str] = None) -> List[LanguageConfig]:
        """
        Returns configurations for the languages that need generation.
        """
        if not requested_languages:
            logger.info("No explicit languages requested, defaulting to all supported.")
            return self.supported_languages
            
        targets = [lang for lang in self.supported_languages if lang.language_code in requested_languages]
        logger.info(f"Planned targets: {[t.language_code for t in targets]}")
        return targets
