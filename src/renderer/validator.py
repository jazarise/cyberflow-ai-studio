import os
import logging
from .config import default_config

logger = logging.getLogger(__name__)

class VideoValidator:
    def __init__(self, config=default_config):
        self.config = config

    def validate(self, filepath: str) -> bool:
        if not os.path.exists(filepath):
            logger.error(f"Output video {filepath} does not exist.")
            return False
            
        size_bytes = os.path.getsize(filepath)
        if size_bytes < 1024:
            logger.error(f"Output video {filepath} is abnormally small ({size_bytes} bytes).")
            return False
            
        logger.info(f"Video {filepath} successfully validated (Size: {size_bytes} bytes).")
        return True
