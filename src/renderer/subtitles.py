import os
from src.visuals.models import VisualPlan
import datetime

class SubtitleEngine:
    @staticmethod
    def generate_srt(plan: VisualPlan, output_path: str):
        """
        Generates an .srt file from the SubtitlePlans in the VisualPlan.
        """
        def format_time(seconds: float) -> str:
            td = datetime.timedelta(seconds=seconds)
            # td could be something like 0:00:05.123000
            # We want HH:MM:SS,mmm
            total_seconds = int(td.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            secs = total_seconds % 60
            millis = int(td.microseconds / 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
            
        index = 1
        with open(output_path, 'w', encoding='utf-8') as f:
            for scene in plan.scenes:
                for subtitle in scene.subtitles:
                    f.write(f"{index}\n")
                    f.write(f"{format_time(subtitle.start)} --> {format_time(subtitle.end)}\n")
                    f.write(f"{subtitle.text}\n\n")
                    index += 1
