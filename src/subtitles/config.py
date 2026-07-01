from pydantic import BaseModel

class BrandConfig(BaseModel):
    font_family: str = "Arial"
    font_size: int = 48
    font_color: str = "#FFFFFF"
    background_color: str = "transparent" # or "#00000080"
    outline_color: str = "#000000"
    outline_width: int = 2
    max_wpm: int = 200
    safe_zone_bottom_percent: int = 15

default_brand_config = BrandConfig()
