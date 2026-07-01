import pytest
import json
from src.ai.schemas import StoryboardContent, Scene
from src.animation import AnimationEngine
from src.animation.easing import Easing
from src.animation.keyframes import KeyframeGenerator
from src.animation.models import AnimationDef

@pytest.fixture
def dummy_storyboard():
    return StoryboardContent(
        scenes=[
            Scene(description="s1", visual_prompt="v1", narration_snippet="n1"),
            Scene(description="s2", visual_prompt="v2", narration_snippet="n2")
        ]
    )

@pytest.fixture
def mock_animations_env(tmp_path):
    anim_dir = tmp_path / "animations"
    anim_dir.mkdir()
    
    fade_in = anim_dir / "fade_in.json"
    fade_in.write_text(json.dumps({
        "name": "fade_in",
        "duration_ms": 1000,
        "easing_type": "ease_in",
        "target_properties": ["opacity"],
        "start_values": {"opacity": 0.0},
        "end_values": {"opacity": 1.0}
    }))
    
    return str(anim_dir)

def test_easing_functions():
    assert Easing.linear(0.5) == 0.5
    assert Easing.ease_in(0.5) == 0.25 # 0.5 * 0.5
    
def test_keyframe_generation():
    anim = AnimationDef(
        name="test",
        duration_ms=1000,
        easing_type="linear",
        target_properties=["opacity"],
        start_values={"opacity": 0.0},
        end_values={"opacity": 1.0}
    )
    # Using 10 fps to make math easy (100ms per frame)
    # 1000ms / 100ms = 10 frames + 1 for the 0th frame = 11 frames
    frames = KeyframeGenerator.generate(start_time_ms=0, anim_def=anim, fps=10)
    
    assert len(frames) == 11
    assert frames[0].timestamp_ms == 0
    assert frames[0].properties["opacity"] == 0.0
    
    assert frames[-1].timestamp_ms == 1000
    assert frames[-1].properties["opacity"] == 1.0
    
    # Midpoint
    assert frames[5].timestamp_ms == 500
    assert frames[5].properties["opacity"] == 0.5

def test_engine_timeline_generation(dummy_storyboard, mock_animations_env):
    engine = AnimationEngine(assets_dir=mock_animations_env)
    
    project = engine.generate_timeline(dummy_storyboard)
    
    assert project.total_duration_ms == 10000 # 2 scenes * 5000ms
    assert len(project.scenes) == 2
    
    s1 = project.scenes[0]
    assert s1.start_time_ms == 0
    assert s1.end_time_ms == 5000
    assert len(s1.tracks) > 0
    
    # Check if fade_in was applied (should generate keyframes on the tracks)
    assert len(s1.tracks[0].keyframes) > 0
    
    # Verify chronological order
    last_time = -1
    for kf in s1.tracks[0].keyframes:
        assert kf.timestamp_ms >= last_time
        last_time = kf.timestamp_ms
