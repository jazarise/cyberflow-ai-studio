from .models import ThumbnailVariant, ThumbnailScore
import random
import logging

logger = logging.getLogger(__name__)

class ThumbnailScorer:
    def __init__(self):
        pass

    def score(self, variant: ThumbnailVariant) -> ThumbnailScore:
        """
        Evaluate a thumbnail variant.
        In a real app, this would use computer vision / contrast checking algorithms.
        For MVP, we generate a random high score.
        """
        
        # Mock logic
        readability = random.randint(80, 100)
        contrast = random.randint(80, 100)
        brand = random.randint(90, 100)
        visual_balance = random.randint(70, 95)
        keyword_emphasis = random.randint(85, 100)
        click_appeal = random.randint(80, 95)
        
        overall = int((readability + contrast + brand + visual_balance + click_appeal) / 5)
        
        score = ThumbnailScore(
            variant=variant.variant_id,
            readability=readability,
            contrast=contrast,
            brand=brand,
            visual_balance=visual_balance,
            keyword_emphasis=keyword_emphasis,
            click_appeal=click_appeal,
            overall=overall
        )
        
        logger.info(f"Scored variant {variant.variant_id}: {overall}")
        return score
