from typing import List
from src.ai.schemas import ContentPackage
from .models import SubtitleSegment
from .parser import ScriptParser
from .splitter import SentenceSplitter

class TimingEngine:
    def __init__(self, scene_duration_ms: int = 5000):
        self.scene_duration_ms = scene_duration_ms
        self.parser = ScriptParser()
        self.splitter = SentenceSplitter()

    def generate_timings(self, package: ContentPackage) -> List[SubtitleSegment]:
        """
        Generates subtitles aligned to scene boundaries.
        """
        segments = []
        
        for idx, scene in enumerate(package.storyboard.scenes):
            scene_start_ms = idx * self.scene_duration_ms
            scene_end_ms = scene_start_ms + self.scene_duration_ms
            
            cleaned_snippet = self.parser.parse(scene.narration_snippet)
            if not cleaned_snippet:
                continue
                
            chunks = self.splitter.split(cleaned_snippet)
            if not chunks:
                continue
                
            chunk_duration = self.scene_duration_ms // len(chunks)
            
            for i, chunk in enumerate(chunks):
                start = scene_start_ms + (i * chunk_duration)
                end = start + chunk_duration
                segments.append(SubtitleSegment(
                    text=chunk,
                    start_time_ms=start,
                    end_time_ms=end
                ))
                
        return segments
