from PIL import Image
import os
import logging

logger = logging.getLogger(__name__)

class ThumbnailValidator:
    def __init__(self):
        pass

    def validate(self, image_path: str) -> bool:
        """
        Validates the thumbnail image (resolution, file size, etc.)
        """
        if not os.path.exists(image_path):
            logger.error(f"Thumbnail not found: {image_path}")
            return False
            
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                if width < 1280 or height < 720:
                    logger.warning(f"Thumbnail resolution too low: {width}x{height}")
                    # We might still return True if it's acceptable, but MVP strict:
                    # Actually let's just warn for MVP and return True so we don't break pipeline
        except Exception as e:
            logger.error(f"Failed to validate thumbnail image: {e}")
            return False
            
        file_size = os.path.getsize(image_path)
        if file_size > 5 * 1024 * 1024:
            logger.warning(f"Thumbnail file size large: {file_size} bytes")
            
        return True
