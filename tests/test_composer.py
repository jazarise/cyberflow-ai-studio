import pytest
import json
from src.ai.schemas import StoryboardContent, Scene
from src.composer import ComposerEngine, LayerZIndex
from src.composer.models import RenderTimeline

@pytest.fixture
def dummy_storyboard():
    return StoryboardContent(
        scenes=[
            Scene(
                description="Intro", 
                visual_prompt="v1", 
                narration_snippet="n1",
                duration_seconds=3,
                on_screen_text="Welcome to CyberFlow",
                required_assets=["logo"],
                suggested_animations=["fade_in"],
                transition_out="cross_dissolve"
            ),
            Scene(
                description="Main", 
                visual_prompt="v2", 
                narration_snippet="n2",
                duration_seconds=7,
                required_assets=["router_icon"],
                transition_out="fade"
            )
        ]
    )

def test_composer_engine_compile(dummy_storyboard, tmp_path):
    output_dir = tmp_path / "output"
    engine = ComposerEngine(str(output_dir))
    
    filepath = engine.compile_timeline(dummy_storyboard)
    
    # Check export file exists
    assert (output_dir / "render_timeline.json").exists()
    
    with open(filepath, "r") as f:
        data = json.load(f)
        
    timeline = RenderTimeline(**data)
    
    # Assert duration math
    assert timeline.video_duration_ms == 10000 # 3s + 7s
    assert len(timeline.scenes) == 2
    
    # Assert Scene 1 constraints
    scene_1 = timeline.scenes[0]
    assert scene_1.duration_ms == 3000
    assert scene_1.end_time_ms == 3000
    assert scene_1.transition_out == "cross_dissolve"
    
    # Assert Layer Sorting (Background -> Icons -> Text)
    # bg_default (10), logo (40), Welcome text (60)
    assert scene_1.elements[0].layer == LayerZIndex.BACKGROUND
    assert scene_1.elements[1].layer == LayerZIndex.ICONS
    assert scene_1.elements[2].layer == LayerZIndex.TEXT
    
    # Assert Text properties mapped correctly
    assert scene_1.elements[2].text_content == "Welcome to CyberFlow"
    assert "fade_in" in scene_1.elements[2].animations
    
    # Assert Scene 2 starts EXACTLY when Scene 1 ends
    scene_2 = timeline.scenes[1]
    assert scene_2.start_time_ms == 3000
    assert scene_2.end_time_ms == 10000
