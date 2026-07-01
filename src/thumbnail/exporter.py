import os
from pathlib import Path
from PIL import Image

class ThumbnailExporter:
    @staticmethod
    def export(img: Image.Image, output_dir: str, lesson_id: int) -> str:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        filename = f"lesson_{lesson_id}.png"
        filepath = os.path.join(output_dir, filename)
        
        img.save(filepath, "PNG")
        return filepath
