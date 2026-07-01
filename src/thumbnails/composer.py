from PIL import Image, ImageDraw, ImageFont
import logging
from .models import ThumbnailConcept, ThumbnailLayout

logger = logging.getLogger(__name__)

class ThumbnailComposer:
    def __init__(self):
        pass

    def compose(self, base_image_path: str, concept: ThumbnailConcept, layout: ThumbnailLayout, output_path: str) -> str:
        """
        Adds text, shapes, and branding to the AI-generated base image.
        """
        try:
            img = Image.open(base_image_path)
            draw = ImageDraw.Draw(img)
            
            # Draw big bold text (Headline)
            # In MVP, we use default font since we don't have a reliable TrueType path cross-platform here
            try:
                # Attempt to load a generic font
                font = ImageFont.truetype("arial.ttf", 60)
            except IOError:
                font = ImageFont.load_default()
                
            draw.text((50, 600), concept.headline, fill=(255, 255, 255), font=font)
            
            # Save composite
            img.save(output_path)
            return output_path
            
        except Exception as e:
            logger.error(f"Composition failed: {e}")
            # If composition fails, just return the base image
            return base_image_path
