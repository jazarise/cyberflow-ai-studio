from PIL import Image, ImageDraw
from .models import ThumbnailTemplate, BrandingConfig
from .layout import TextLayout

class BrandingEngine:
    def __init__(self, branding: BrandingConfig):
        self.branding = branding

    def apply_branding(self, template: ThumbnailTemplate, title_text: str) -> Image.Image:
        """
        Composites the background, branding colors, and text into a PIL Image.
        """
        res = template.layout.resolution
        # Create base image
        img = Image.new("RGB", res, color=template.bg_color)
        draw = ImageDraw.Draw(img)
        
        # Draw a branding accent bar
        bar_height = 20
        draw.rectangle([0, res[1] - bar_height, res[0], res[1]], fill=self.branding.brand_color_primary)
        
        # In a real app we'd load and paste a logo image here using template.layout.logo_xy
        # draw.text(template.layout.logo_xy, "CyberFlow Logo", fill=self.branding.brand_color_secondary)
        
        # Apply Text Layout
        TextLayout.draw_wrapped_text(draw, title_text, template.layout, self.branding.font_name)
        
        return img
