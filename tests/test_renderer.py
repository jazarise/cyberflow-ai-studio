import pytest
import os
from src.visuals.models import VisualPlan, ScenePlan, SubtitlePlan, AnimationPlan, VisualObject
from src.renderer.subtitles import SubtitleEngine
from src.renderer.animations import AnimationEngine
from src.renderer.timeline import TimelineEngine
from src.renderer.composer import FrameComposer

def test_subtitle_engine(tmp_path):
    plan = VisualPlan(
        lesson_id="test",
        video_duration=5.0,
        scenes=[
            ScenePlan(
                id=1,
                start=0.0,
                end=5.0,
                duration=5.0,
                subtitles=[
                    SubtitlePlan(text="Hello", start=0.0, end=2.5),
                    SubtitlePlan(text="World", start=2.5, end=5.0)
                ]
            )
        ]
    )
    srt_path = str(tmp_path / "test.srt")
    SubtitleEngine.generate_srt(plan, srt_path)
    
    assert os.path.exists(srt_path)
    with open(srt_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    assert "1" in content
    assert "00:00:00,000 --> 00:00:02,500" in content
    assert "Hello" in content
    assert "2" in content
    assert "00:00:02,500 --> 00:00:05,000" in content
    assert "World" in content

def test_animation_engine():
    # Fade over 2 seconds
    x, y, op = AnimationEngine.calculate_state("fade", 2.0, 1.0)
    assert op == 127 # ~50%
    
    # Slide left over 1 second, at 0.5s
    x, y, op = AnimationEngine.calculate_state("slide_left", 1.0, 0.5)
    assert x == 250.0 # 500 * 0.5
    
def test_timeline_engine():
    plan = VisualPlan(
        lesson_id="test",
        video_duration=2.0,
        scenes=[
            ScenePlan(id=1, start=0.0, end=1.0, duration=1.0),
            ScenePlan(id=2, start=1.0, end=2.0, duration=1.0)
        ]
    )
    timeline = TimelineEngine(plan, fps=10) # 20 frames total
    
    frames = list(timeline.frames())
    assert len(frames) == 20
    assert frames[0][2].id == 1
    assert frames[19][2].id == 2
    
def test_composer():
    # Smoke test the composer to ensure it returns raw bytes
    plan = VisualPlan(
        lesson_id="test",
        video_duration=1.0,
        scenes=[
            ScenePlan(id=1, start=0.0, end=1.0, duration=1.0, objects=[
                VisualObject(id="obj1", asset_ref="missing_asset")
            ])
        ]
    )
    composer = FrameComposer()
    frame_bytes = composer.compose_frame(plan.scenes[0], 0.5)
    
    assert isinstance(frame_bytes, bytes)
    assert len(frame_bytes) > 0
