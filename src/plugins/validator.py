from .models import PluginManifest
import logging

logger = logging.getLogger(__name__)

class PluginValidator:
    @staticmethod
    def validate_manifest(data: dict) -> bool:
        required_fields = ["plugin_id", "name", "version", "capabilities", "class_name"]
        for field in required_fields:
            if field not in data:
                logger.error(f"Manifest missing required field: {field}")
                return False
        return True
