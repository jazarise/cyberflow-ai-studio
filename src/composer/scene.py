from src.ai.schemas import Scene
from .models import RenderScene, RenderElement, LayerZIndex
from .layers import LayerManager

class SceneBuilder:
    @staticmethod
    def build(scene_ai: Scene, scene_index: int, start_time_ms: int) -> RenderScene:
        duration_ms = scene_ai.duration_seconds * 1000
        end_time_ms = start_time_ms + duration_ms
        
        elements = []
        
        # Background
        elements.append(RenderElement(
            element_id="bg_default",
            layer=LayerZIndex.BACKGROUND,
            asset_id="bg_default"
        ))
        
        # On-screen text
        if scene_ai.on_screen_text:
            text_el = LayerManager.create_text_element(scene_ai.on_screen_text)
            if scene_ai.suggested_animations:
                text_el.animations.extend(scene_ai.suggested_animations)
            elements.append(text_el)
            
        # Required Assets
        for asset in scene_ai.required_assets:
            elements.append(LayerManager.create_asset_element(asset))
            
        return RenderScene(
            scene_id=scene_index,
            start_time_ms=start_time_ms,
            end_time_ms=end_time_ms,
            duration_ms=duration_ms,
            elements=elements,
            transition_out=scene_ai.transition_out
        )
