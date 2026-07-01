from .models import SceneTimeline, AnimationDef
from .effects import EffectRegistry
from .keyframes import KeyframeGenerator
import logging

logger = logging.getLogger(__name__)

class TransitionsEngine:
    def __init__(self, registry: EffectRegistry):
        self.registry = registry

    def apply_transition(self, prev_scene: SceneTimeline, next_scene: SceneTimeline, transition_name: str = "fade_in"):
        """
        Applies a transition effect between two scenes.
        For simplicity, this generates keyframes on the next_scene's background track.
        """
        try:
            effect = self.registry.get_effect(transition_name)
        except KeyError:
            logger.warning(f"Transition '{transition_name}' not found. Skipping transition.")
            return
            
        # Example: fade in the background of next_scene
        bg_track = next((t for t in next_scene.tracks if t.layer_name == "background"), None)
        if not bg_track:
            return
            
        frames = KeyframeGenerator.generate(next_scene.start_time_ms, effect)
        bg_track.keyframes.extend(frames)
