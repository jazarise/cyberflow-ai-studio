import pytest
from src.visuals.timeline import TimelinePlanner
from src.visuals.models import VisualPlan
from src.visuals.validator import VisualValidator
from src.visuals.engine import VisualEngine

@pytest.fixture
def mock_storyboard():
    return {
        "scenes": [
            {
                "description": "Scene 1",
                "visual_prompt": "Prompt 1",
                "narration_snippet": "This is scene one.",
                "duration_seconds": 3,
                "visual_objective": "Obj 1",
                "on_screen_text": "Text 1",
                "required_assets": ["bg_1"],
                "suggested_animations": ["fade"],
                "transition_out": "cut"
            },
            {
                "description": "Scene 2",
                "visual_prompt": "Prompt 2",
                "narration_snippet": "This is scene two, let's learn something.",
                "duration_seconds": 5,
                "visual_objective": "Obj 2",
                "on_screen_text": "Text 2",
                "required_assets": ["router_icon"],
                "suggested_animations": ["slide"],
                "transition_out": "fade"
            }
        ]
    }

def test_timeline_planner(mock_storyboard):
    planner = TimelinePlanner()
    plan = planner.create_plan("test_lesson", mock_storyboard)
    
    assert plan.lesson_id == "test_lesson"
    assert plan.video_duration == 8.0
    assert len(plan.scenes) == 2
    
    # Check scene 1
    s1 = plan.scenes[0]
    assert s1.start == 0.0
    assert s1.end == 3.0
    assert s1.duration == 3.0
    assert s1.objects[0].asset_ref == "bg_1"
    assert s1.animations[0].animation == "fade"
    # Subtitles check
    assert len(s1.subtitles) > 0
    assert s1.subtitles[0].start == 0.0
    
    # Check scene 2
    s2 = plan.scenes[1]
    assert s2.start == 3.0
    assert s2.end == 8.0
    assert s2.duration == 5.0
    assert s2.objects[0].asset_ref == "router_icon"

def test_visual_validator(mock_storyboard):
    planner = TimelinePlanner()
    plan = planner.create_plan("test_lesson", mock_storyboard)
    
    # Engine creates it with dummy asset manager
    engine = VisualEngine()
    is_valid = VisualValidator.validate_plan(plan, engine.asset_manager)
    assert is_valid is True
    
    # Break the plan
    plan.scenes[1].start = 4.0 # Gap of 1s
    is_valid_broken = VisualValidator.validate_plan(plan, engine.asset_manager)
    assert is_valid_broken is False
