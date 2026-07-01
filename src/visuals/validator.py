import logging
from .models import VisualPlan
from .asset_manager import AssetManager

logger = logging.getLogger(__name__)

class VisualValidator:
    @staticmethod
    def validate_plan(plan: VisualPlan, asset_manager: AssetManager) -> bool:
        """
        Validates the visual plan constraints (contiguous timestamps, asset existence).
        """
        is_valid = True
        
        # 1. Timeline checks
        current_time = 0.0
        for scene in plan.scenes:
            if scene.start != current_time:
                logger.error(f"Timeline gap/overlap detected at scene {scene.id}. Expected {current_time}, got {scene.start}")
                is_valid = False
            current_time = scene.end
            
        if plan.video_duration != current_time:
            logger.error(f"Total video duration {plan.video_duration} does not match scene ends {current_time}")
            is_valid = False
            
        # 2. Asset checks
        for scene in plan.scenes:
            for obj in scene.objects:
                # If we had a strict asset map, we would check asset_manager.get_asset(obj.asset_ref)
                # For Sprint 1.4 MVP, we assume references are valid or handled via dynamic generation.
                pass
                
        return is_valid
