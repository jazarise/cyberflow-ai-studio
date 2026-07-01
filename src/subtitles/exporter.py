import datetime
from typing import List
from pathlib import Path
from .models import SubtitleSegment

class SRTExporter:
    @staticmethod
    def _format_time(ms: int) -> str:
        delta = datetime.timedelta(milliseconds=ms)
        # Handle zero padding correctly
        total_seconds = int(delta.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        milliseconds = ms % 1000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    def export(self, segments: List[SubtitleSegment], output_path: str):
        content = []
        for i, seg in enumerate(segments, start=1):
            start_str = self._format_time(seg.start_time_ms)
            end_str = self._format_time(seg.end_time_ms)
            content.append(f"{i}")
            content.append(f"{start_str} --> {end_str}")
            content.append(seg.text)
            content.append("") # Empty line between subtitles
            
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(content))
