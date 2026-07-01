import logging
from typing import Dict, Any, List
from .models import LocalizedScript
from .glossary import GlossaryEnforcer

logger = logging.getLogger(__name__)

class ScriptLocalizer:
    def __init__(self, provider):
        self.provider = provider
        self.glossary = GlossaryEnforcer()

    def localize_script(self, script: Dict[str, Any], target_language: str) -> LocalizedScript:
        logger.info(f"Localizing script to {target_language}")
        
        # In a real setup, we'd pass the whole script to an LLM with glossary context.
        # Here we mock it by translating piece by piece.
        
        title = self.provider.translate(script.get("title", ""), target_language)
        hook = self.provider.translate(script.get("hook", ""), target_language)
        cta = self.provider.translate(script.get("cta", ""), target_language)
        
        body = []
        for p in script.get("body", []):
            body.append(self.provider.translate(p, target_language))
            
        keywords = []
        for k in script.get("keywords", []):
            keywords.append(self.provider.translate(k, target_language))

        # Validate
        for original, localized in zip(script.get("body", []), body):
            self.glossary.validate_text(original, localized, target_language)

        return LocalizedScript(
            language_code=target_language,
            title=title,
            hook=hook,
            body=body,
            cta=cta,
            keywords=keywords
        )
