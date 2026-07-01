import pytest
import os
import json
from src.visuals.models import VisualPlan, ScenePlan, SubtitlePlan
from src.subtitles.engine import SubtitleEngine, SubtitleValidationError
from src.subtitles.config import BrandConfig

@pytest.fixture
def valid_plan():
    return VisualPlan(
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
    
@pytest.fixture
def invalid_overlap_plan():
    return VisualPlan(
        lesson_id="test",
        video_duration=5.0,
        scenes=[
            ScenePlan(
                id=1,
                start=0.0,
                end=5.0,
                duration=5.0,
                subtitles=[
                    SubtitlePlan(text="Hello", start=0.0, end=3.0),
                    SubtitlePlan(text="World", start=2.5, end=5.0)
                ]
            )
        ]
    )

@pytest.fixture
def invalid_speed_plan():
    return VisualPlan(
        lesson_id="test",
        video_duration=5.0,
        scenes=[
            ScenePlan(
                id=1,
                start=0.0,
                end=5.0,
                duration=5.0,
                subtitles=[
                    # 50 words in 1 second = 3000 WPM
                    SubtitlePlan(text="word " * 50, start=0.0, end=1.0)
                ]
            )
        ]
    )

def test_subtitle_validation_success(valid_plan):
    engine = SubtitleEngine()
    assert engine.validate_plan(valid_plan) is True

def test_subtitle_validation_overlap(invalid_overlap_plan):
    engine = SubtitleEngine()
    with pytest.raises(SubtitleValidationError, match="Overlap detected"):
        engine.validate_plan(invalid_overlap_plan)

def test_subtitle_validation_speed(invalid_speed_plan):
    engine = SubtitleEngine(BrandConfig(max_wpm=250))
    with pytest.raises(SubtitleValidationError, match="Reading speed too fast"):
        engine.validate_plan(invalid_speed_plan)

def test_vtt_generation(tmp_path, valid_plan):
    engine = SubtitleEngine()
    vtt_path = str(tmp_path / "test.vtt")
    engine.generate_vtt(valid_plan, vtt_path)
    
    assert os.path.exists(vtt_path)
    with open(vtt_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    assert "WEBVTT" in content
    assert "00:00:00.000 --> 00:00:02.500" in content
    assert "Hello" in content
    assert "00:00:02.500 --> 00:00:05.000" in content
    assert "World" in content
    assert "font-family: Arial" in content

def test_json_generation(tmp_path, valid_plan):
    engine = SubtitleEngine()
    json_path = str(tmp_path / "test.json")
    engine.generate_captions_json(valid_plan, json_path)
    
    assert os.path.exists(json_path)
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    assert data["metadata"]["lesson_id"] == "test"
    assert data["metadata"]["styling"]["font_family"] == "Arial"
    assert len(data["captions"]) == 2
    assert data["captions"][0]["text"] == "Hello"
