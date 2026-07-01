from src.thumbnails.generator import BaseThumbnailProvider
from src.thumbnails.models import ThumbnailConcept, ThumbnailLayout
from PIL import Image, ImageDraw, ImageFont
import os

class TemplateProvider(BaseThumbnailProvider):
    def generate_image(self, concept: ThumbnailConcept, layout: ThumbnailLayout, output_path: str) -> str:
        # Create a simple fallback template image (1280x720)
        img = Image.new('RGB', (1280, 720), color=(50, 50, 100))
        draw = ImageDraw.Draw(img)
        
        # Simple text
        draw.text((100, 100), f"Template Fallback", fill=(255, 255, 255))
        draw.text((100, 200), f"Topic: {concept.topic}", fill=(200, 200, 255))
        draw.text((100, 300), f"Headline: {concept.headline}", fill=(200, 200, 255))
        
        img.save(output_path)
        return output_path
