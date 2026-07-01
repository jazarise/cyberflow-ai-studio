import logging
from .models import LocalizedScript

logger = logging.getLogger(__name__)

class LocalizationValidator:
    def __init__(self):
        pass

    def validate(self, script: LocalizedScript) -> bool:
        """
        Validate grammar, length limits, etc.
        For MVP, we just check title length (e.g., YouTube limit 100 chars)
        """
        if len(script.title) > 100:
            logger.warning(f"Title for {script.language_code} is too long ({len(script.title)} chars)")
            return False
            
        if not script.body:
            logger.warning(f"Localized script for {script.language_code} has no body")
            return False
            
        return True
