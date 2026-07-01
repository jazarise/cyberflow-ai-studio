from src.thumbnails.generator import BaseThumbnailProvider
from src.thumbnails.models import ThumbnailConcept, ThumbnailLayout
from PIL import Image, ImageDraw

class LocalProvider(BaseThumbnailProvider):
    def generate_image(self, concept: ThumbnailConcept, layout: ThumbnailLayout, output_path: str) -> str:
        # Mock Local (Stable Diffusion) Image Generation
        img = Image.new('RGB', (1280, 720), color=(100, 50, 30))
        draw = ImageDraw.Draw(img)
        draw.text((100, 100), f"Local SD Gen: {concept.topic}", fill=(255, 255, 255))
        img.save(output_path)
        return output_path
