from typing import Iterator
from src.visuals.models import VisualPlan, ScenePlan

class TimelineEngine:
    def __init__(self, plan: VisualPlan, fps: int = 30):
        self.plan = plan
        self.fps = fps
        self.total_frames = int(plan.video_duration * fps)

    def get_scene_for_time(self, time_sec: float) -> ScenePlan:
        for scene in self.plan.scenes:
            if scene.start <= time_sec <= scene.end:
                return scene
        # Fallback to last scene if rounding issues
        if self.plan.scenes:
            return self.plan.scenes[-1]
        return None

    def frames(self) -> Iterator[tuple]:
        """
        Yields (frame_number, time_sec, active_scene)
        """
        for frame_num in range(self.total_frames):
            time_sec = frame_num / self.fps
            scene = self.get_scene_for_time(time_sec)
            yield frame_num, time_sec, scene
