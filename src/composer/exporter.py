import json
import os
from .models import RenderTimeline

class TimelineExporter:
    @staticmethod
    def export(timeline: RenderTimeline, output_dir: str, filename: str = "render_timeline.json") -> str:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(timeline.model_dump_json(indent=2))
            
        return filepath
