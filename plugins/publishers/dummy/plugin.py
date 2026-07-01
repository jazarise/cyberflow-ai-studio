from src.plugins.interfaces import BasePublisher
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class DummyPublisher(BasePublisher):
    def initialize(self):
        logger.info("Dummy publisher initialized")
        
    def publish(self, video_path: str, metadata: Dict[str, Any]) -> bool:
        logger.info(f"DUMMY PUBLISH: {video_path}")
        return True
