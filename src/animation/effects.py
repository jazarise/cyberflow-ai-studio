import json
import os
import logging
from typing import Dict
from .models import AnimationDef

logger = logging.getLogger(__name__)

class EffectRegistry:
    def __init__(self, base_dir: str = "assets/animations"):
        self.base_dir = base_dir
        self.effects: Dict[str, AnimationDef] = {}
        self._load_effects()

    def _load_effects(self):
        if not os.path.exists(self.base_dir):
            logger.warning(f"Animations directory {self.base_dir} not found.")
            return
            
        for filename in os.listdir(self.base_dir):
            if filename.endswith(".json"):
                path = os.path.join(self.base_dir, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        anim = AnimationDef(**data)
                        self.effects[anim.name] = anim
                except Exception as e:
                    logger.error(f"Failed to load animation {filename}: {e}")

    def get_effect(self, name: str) -> AnimationDef:
        if name not in self.effects:
            raise KeyError(f"Animation effect '{name}' not found.")
        return self.effects[name]
