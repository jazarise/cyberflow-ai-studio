from pydantic import BaseModel

class RenderConfig(BaseModel):
    width: int = 1080
    height: int = 1920
    fps: int = 30
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    bitrate: str = "5M"
    music_volume: float = 0.1
    narration_volume: float = 1.0
