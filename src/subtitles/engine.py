import os
import json
import logging
import datetime
from typing import List, Tuple
from src.visuals.models import VisualPlan, SubtitlePlan
from .config import BrandConfig, default_brand_config

logger = logging.getLogger(__name__)

class SubtitleValidationError(Exception):
    pass

class SubtitleEngine:
    def __init__(self, brand_config: BrandConfig = default_brand_config):
        self.brand_config = brand_config

    def validate_plan(self, plan: VisualPlan) -> bool:
        """
        Validates timing, overlaps, and reading speed.
        Raises SubtitleValidationError if validation fails.
        """
        last_end = -1.0
        
        for scene in plan.scenes:
            for sub in scene.subtitles:
                if sub.start >= sub.end:
                    raise SubtitleValidationError(f"Invalid timing: start ({sub.start}) >= end ({sub.end}) for '{sub.text}'")
                    
                if sub.start < last_end:
                    raise SubtitleValidationError(f"Overlap detected: start ({sub.start}) < last_end ({last_end}) for '{sub.text}'")
                    
                last_end = sub.end
                
                # Check WPM
                word_count = len(sub.text.split())
                duration_mins = (sub.end - sub.start) / 60.0
                if duration_mins > 0:
                    wpm = word_count / duration_mins
                    if wpm > self.brand_config.max_wpm:
                        raise SubtitleValidationError(f"Reading speed too fast: {wpm:.1f} WPM (max {self.brand_config.max_wpm}) for '{sub.text}'")
                        
        return True

    def generate_vtt(self, plan: VisualPlan, output_path: str):
        def format_time(seconds: float) -> str:
            td = datetime.timedelta(seconds=seconds)
            total_seconds = int(td.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            secs = total_seconds % 60
            millis = int(td.microseconds / 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
            
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            
            # Optionally write styling block
            f.write("STYLE\n")
            f.write("::cue {\n")
            f.write(f"  font-family: {self.brand_config.font_family};\n")
            f.write(f"  color: {self.brand_config.font_color};\n")
            f.write(f"  background-color: {self.brand_config.background_color};\n")
            f.write("}\n\n")
            
            for scene in plan.scenes:
                for sub in scene.subtitles:
                    f.write(f"{format_time(sub.start)} --> {format_time(sub.end)}\n")
                    f.write(f"{sub.text}\n\n")

    def generate_captions_json(self, plan: VisualPlan, output_path: str):
        captions = []
        for scene in plan.scenes:
            for sub in scene.subtitles:
                captions.append({
                    "start": sub.start,
                    "end": sub.end,
                    "text": sub.text
                })
                
        payload = {
            "metadata": {
                "lesson_id": plan.lesson_id,
                "video_duration": plan.video_duration,
                "styling": self.brand_config.model_dump()
            },
            "captions": captions
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, indent=2)

    def process(self, plan: VisualPlan, output_dir: str) -> Tuple[str, str]:
        """
        Validates and generates VTT/JSON files.
        Returns paths to (vtt_file, json_file)
        """
        self.validate_plan(plan)
        
        vtt_path = os.path.join(output_dir, f"{plan.lesson_id}.vtt")
        json_path = os.path.join(output_dir, f"{plan.lesson_id}_captions.json")
        
        self.generate_vtt(plan, vtt_path)
        self.generate_captions_json(plan, json_path)
        
        return vtt_path, json_path
