from typing import Iterator
from src.composer.models import RenderTimeline
from .composer import FrameComposer
from .config import default_config

class FrameGenerator:
    def __init__(self, timeline: RenderTimeline, config=default_config):
        self.timeline = timeline
        self.config = config
        self.composer = FrameComposer(config)

    def get_scene_for_time(self, time_ms: int):
        for scene in self.timeline.scenes:
            if scene.start_time_ms <= time_ms < scene.end_time_ms:
                return scene
        # Return the last scene if exactly at the end
        if self.timeline.scenes:
            return self.timeline.scenes[-1]
        return None

    def generate_frames(self) -> Iterator[bytes]:
        """
        Yields raw RGB bytes for every frame in the video.
        """
        total_frames = int((self.timeline.video_duration_ms / 1000.0) * self.config.fps)
        time_per_frame_ms = 1000.0 / self.config.fps
        
        for i in range(total_frames):
            time_ms = int(i * time_per_frame_ms)
            scene = self.get_scene_for_time(time_ms)
            
            if scene:
                img = self.composer.compose_frame(scene, time_ms)
                yield img.tobytes()
            else:
                # Yield a blank frame if no scene found
                yield b'\x00' * (self.config.width * self.config.height * 3)
