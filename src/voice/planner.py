from typing import Dict, Any, List
from .models import SpeechSegment, VoiceProfile
import re

class VoicePlanner:
    def __init__(self):
        pass

    def plan(self, script: Dict[str, Any], profile: VoiceProfile) -> List[SpeechSegment]:
        """
        Converts the script dict into a list of SpeechSegments.
        """
        segments = []
        
        # Helper to extract text and handle pauses
        def _add_text(text: str):
            if not text:
                return
            # A simple heuristic: split by newlines for natural pauses
            lines = text.strip().split("\n")
            for line in lines:
                if not line.strip():
                    continue
                segments.append(SpeechSegment(
                    text=line.strip(),
                    language=profile.language,
                    speech_rate=profile.speed
                ))
                # Add a brief pause after paragraphs
                segments.append(SpeechSegment(
                    text="",
                    pause_duration_seconds=0.5,
                    language=profile.language
                ))

        if "hook" in script:
            _add_text(script["hook"])
            segments.append(SpeechSegment(text="", pause_duration_seconds=1.0))
            
        if "body" in script:
            for section in script["body"]:
                _add_text(section)
                
        if "cta" in script:
            _add_text(script["cta"])
            
        return segments
