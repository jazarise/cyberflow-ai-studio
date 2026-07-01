import logging
from .models import LearningRecommendation

logger = logging.getLogger(__name__)

class RecommendationValidator:
    @staticmethod
    def validate(rec: LearningRecommendation) -> bool:
        # Check minimum evidence threshold (mock logic)
        if "Last" in rec.evidence and "videos" in rec.evidence:
            try:
                # Extract the number of videos
                words = rec.evidence.split()
                idx = words.index("Last")
                num = int(words[idx+1])
                if num < 30:
                    logger.warning(f"Insufficient data for {rec.rule.id} (needs 30, got {num})")
                    return False
            except:
                pass
        return True
