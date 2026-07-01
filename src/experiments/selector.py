from .models import ExperimentRecord, Variant
import logging

logger = logging.getLogger(__name__)

class WinnerSelector:
    def __init__(self):
        pass

    def select_winner(self, record: ExperimentRecord) -> Variant:
        """
        Based on the statistical result, select the winning variant.
        Defaults to control (first variant) if no winner is significant.
        """
        if not record.result:
            logger.warning("No result found in record, defaulting to control.")
            return record.variants[0]
            
        if record.result.is_significant and record.result.winner_variant_id:
            logger.info(f"Selecting significant winner: {record.result.winner_variant_id}")
            for variant in record.variants:
                if variant.variant_id == record.result.winner_variant_id:
                    return variant
                    
        logger.info("Selecting control as winner.")
        return record.variants[0]
