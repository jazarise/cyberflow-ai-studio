import logging
import sys
from .secrets import secrets
from .settings import settings

logger = logging.getLogger(__name__)

class ConfigValidator:
    @staticmethod
    def validate_on_startup():
        """Ensure all required configs and secrets are present before the app starts."""
        try:
            if not secrets.gemini_api_key.get_secret_value():
                raise ValueError("GEMINI_API_KEY is required but empty.")
            if not secrets.telegram_bot_token.get_secret_value():
                raise ValueError("TELEGRAM_BOT_TOKEN is required but empty.")
            
            # If we enable publishing but don't have the keys, we should warn or fail
            if settings.enable_youtube_publishing and not secrets.youtube_client_secret.get_secret_value():
                logger.warning("YouTube publishing is ENABLED but secrets are missing.")
                
            logger.info(f"Configuration validated successfully for environment: {settings.environment}")
            return True
        except Exception as e:
            logger.error(f"Startup Configuration Validation Failed: {e}")
            sys.exit(1)
