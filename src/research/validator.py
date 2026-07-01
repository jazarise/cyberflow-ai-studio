import logging
from .models import Recommendation

logger = logging.getLogger(__name__)

class RecommendationValidator:
    def __init__(self, curriculum_engine=None):
        self.curriculum_engine = curriculum_engine
        
    def validate(self, recommendation: Recommendation) -> bool:
        """
        Ensures we aren't recommending a lesson that already exists.
        """
        # Real implementation: Check if recommendation.topic.topic_name semantically matches
        # any existing node in curriculum_engine.get_all_nodes().
        
        # Mock validation: block if topic is "TCP"
        if "TCP" in recommendation.topic.topic_name and "QUIC" not in recommendation.topic.topic_name:
            logger.info("Blocked recommendation: Topic already covered.")
            return False
            
        return True
