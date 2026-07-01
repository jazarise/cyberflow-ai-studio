from typing import List
from .models import RenderElement, LayerZIndex

class LayerManager:
    @staticmethod
    def sort_elements(elements: List[RenderElement]) -> List[RenderElement]:
        """Sorts elements by their Z-Index layer."""
        return sorted(elements, key=lambda e: e.layer)
        
    @staticmethod
    def create_text_element(text: str) -> RenderElement:
        return RenderElement(
            element_id=f"text_{hash(text)}",
            layer=LayerZIndex.TEXT,
            text_content=text
        )
        
    @staticmethod
    def create_asset_element(asset_id: str) -> RenderElement:
        return RenderElement(
            element_id=f"asset_{asset_id}",
            layer=LayerZIndex.ICONS,
            asset_id=asset_id
        )
