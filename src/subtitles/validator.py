from typing import List
from .models import SubtitleSegment

class SubtitleValidationError(Exception):
    pass

class SubtitleValidator:
    @staticmethod
    def validate(segments: List[SubtitleSegment]):
        if not segments:
            raise SubtitleValidationError("Empty subtitle segments list.")
            
        previous_end = -1
        
        for idx, seg in enumerate(segments):
            if seg.duration_ms < 0:
                raise SubtitleValidationError(f"Negative duration at segment {idx}.")
            
            if not seg.text.strip():
                raise SubtitleValidationError(f"Empty text at segment {idx}.")
                
            if seg.start_time_ms < previous_end:
                raise SubtitleValidationError(f"Overlapping timings at segment {idx}: starts at {seg.start_time_ms} but previous ends at {previous_end}.")
                
            previous_end = seg.end_time_ms
