from src.ai.schemas import ContentPackage, Scene

class VeoPromptBuilder:
    @staticmethod
    def build_scene_prompt(scene: Scene) -> str:
        """
        Converts a single scene into an optimized Veo prompt.
        Ensures consistent vertical framing and educational style.
        """
        base_prompt = scene.visual_prompt
        # Add stylistic enforcements
        enhanced_prompt = (
            f"{base_prompt}. "
            "Educational documentary style. Vertical framing (9:16 aspect ratio). "
            "Well-lit, high quality, consistent focus, no cinematic distractions."
        )
        return enhanced_prompt
