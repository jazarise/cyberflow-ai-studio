import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ThumbnailValidator:
    @staticmethod
    def validate(filepath: str) -> bool:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"Thumbnail validation failed: {filepath} not found.")
            return False
            
        if path.stat().st_size < 100:
            logger.error(f"Thumbnail validation failed: {filepath} is suspiciously small.")
            return False
            
        # Extension check
        if path.suffix.lower() not in ['.png', '.jpg', '.jpeg']:
            logger.error(f"Thumbnail validation failed: {filepath} has invalid extension.")
            return False
            
        return True
