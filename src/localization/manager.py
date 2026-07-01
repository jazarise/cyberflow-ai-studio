import logging
from typing import Dict, Any

from .planner import LocalizationPlanner
from .registry import TranslationProviderRegistry
from .localizer import ScriptLocalizer
from .metadata import MetadataLocalizer
from .validator import LocalizationValidator
from .cache import LocalizationCache

logger = logging.getLogger(__name__)

class LocalizationManager:
    def __init__(self):
        self.planner = LocalizationPlanner()
        self.registry = TranslationProviderRegistry()
        self.validator = LocalizationValidator()
        self.cache = LocalizationCache()
        
    def localize(self, script_data: Dict[str, Any], requested_languages: list = None) -> Dict[str, Dict[str, Any]]:
        logger.info("Starting localization orchestration")
        
        targets = self.planner.plan_target_languages(requested_languages)
        provider = self.registry.get_provider("local") # Default to mock local for MVP
        script_localizer = ScriptLocalizer(provider)
        metadata_localizer = MetadataLocalizer(provider)
        
        results = {}
        
        for target in targets:
            lang_code = target.language_code
            
            # Check cache
            cached_script = self.cache.get(script_data, lang_code)
            if cached_script:
                logger.info(f"Localization cache hit for {lang_code}")
                results[lang_code] = cached_script.model_dump()
                continue
            
            # Localize
            try:
                localized = script_localizer.localize_script(script_data, lang_code)
                meta = metadata_localizer.localize_metadata(localized)
                localized.metadata = meta
                
                # Validate
                if not self.validator.validate(localized):
                    logger.error(f"Validation failed for {lang_code}")
                    continue
                
                # Cache
                self.cache.set(script_data, lang_code, localized)
                
                results[lang_code] = localized.model_dump()
                logger.info(f"Successfully localized to {lang_code}")
                
            except Exception as e:
                logger.error(f"Failed to localize to {lang_code}: {e}")
                
        if not results:
            raise RuntimeError("Failed to generate any localized scripts.")
            
        return results
