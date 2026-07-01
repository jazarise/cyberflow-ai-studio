import logging
from typing import Dict, Any
from .asset_manager import AssetManager
from .selector import AssetSelector
from .timeline import TimelinePlanner
from .validator import VisualValidator
from .models import VisualPlan

logger = logging.getLogger(__name__)

class VisualEngine:
    def __init__(self, base_dir: str = "assets"):
        self.asset_manager = AssetManager(base_dir)
        # Removing asset selector logic for MVP since TimelinePlanner synthesizes references directly
        self.planner = TimelinePlanner()
        self.asset_manager.scan_assets()
        
    def generate_visual_plan(self, lesson_id: str, storyboard_json: Dict[str, Any]) -> VisualPlan:
        logger.info(f"Generating visual plan for lesson {lesson_id}")
        plan = self.planner.create_plan(lesson_id, storyboard_json)
        
        is_valid = VisualValidator.validate_plan(plan, self.asset_manager)
        if not is_valid:
            logger.warning("Visual plan contains broken asset references. Renderer might fallback.")
            
        return plan
