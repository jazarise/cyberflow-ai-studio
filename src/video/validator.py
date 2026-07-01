import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class VideoValidator:
    @staticmethod
    def validate(filepath: str) -> bool:
        """
        Validates that the downloaded/rendered video exists and meets minimum size requirements.
        In a real scenario, this would use ffprobe to check aspect ratio and playability.
        """
        path = Path(filepath)
        if not path.exists():
            logger.error(f"Validation failed: File {filepath} does not exist.")
            return False
            
        size = path.stat().st_size
        if size < 10:  # Less than 10 bytes is definitely an invalid/empty file
            logger.error(f"Validation failed: File {filepath} is too small ({size} bytes).")
            return False
            
        logger.info(f"Video {filepath} passed validation.")
        return True
