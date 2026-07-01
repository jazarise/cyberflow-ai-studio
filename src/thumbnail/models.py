from pydantic import BaseModel
from typing import Tuple

class BrandingConfig(BaseModel):
    brand_color_primary: Tuple[int, int, int] = (25, 118, 210)  # Material Blue
    brand_color_secondary: Tuple[int, int, int] = (33, 33, 33)  # Dark Gray
    font_name: str = "arial.ttf" # Fallback font

class ThumbnailLayout(BaseModel):
    resolution: Tuple[int, int] = (1280, 720)
    text_box_xy: Tuple[int, int] = (100, 200)
    text_box_size: Tuple[int, int] = (1080, 320)
    logo_xy: Tuple[int, int] = (50, 50)

class ThumbnailTemplate(BaseModel):
    name: str
    bg_color: Tuple[int, int, int]
    layout: ThumbnailLayout
