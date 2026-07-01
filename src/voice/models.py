from pydantic import BaseModel, Field
from typing import Optional, List

class VoiceProfile(BaseModel):
    name: str = "Default"
    provider: str = "Local"
    language: str = "en-US"
    voice: str = "default-voice"
    speed: float = 1.0
    pitch: int = 0
    style: Optional[str] = None

class SpeechSegment(BaseModel):
    text: str
    emphasis: Optional[str] = None
    pause_duration_seconds: float = 0.0
    speech_rate: float = 1.0
    tone: Optional[str] = None
    pronunciation_hints: Optional[str] = None
    language: str = "en-US"

class AudioResult(BaseModel):
    audio_path: str
    duration_seconds: float
    format: str = "wav"
    sample_rate: int = 44100
    channels: int = 1
