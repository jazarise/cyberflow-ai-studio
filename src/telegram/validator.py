import os
import logging
from .models import ReviewPackage

logger = logging.getLogger(__name__)

class PackageValidator:
    @staticmethod
    def validate(package: ReviewPackage) -> bool:
        if not os.path.exists(package.video_path):
            logger.error(f"Review validation failed: Video not found at {package.video_path}")
            return False
            
        if not os.path.exists(package.thumbnail_path):
            logger.warning(f"Review validation warning: Thumbnail not found at {package.thumbnail_path}")
            
        if not os.path.exists(package.metadata_json_path):
            logger.error(f"Review validation failed: Metadata not found at {package.metadata_json_path}")
            return False
            
        return True
