import pytest
from pathlib import Path
from src.curriculum.models import Lesson
from src.thumbnail import ThumbnailEngine

@pytest.fixture
def dummy_lesson():
    return Lesson(
        id=1,
        series="Networking Fundamentals",
        title="What is a MAC Address? (And why you need one in 2026)",
        category="Networking",
        difficulty="Beginner",
        estimated_duration_seconds=30,
        objective="Learn about MAC addresses."
    )

def test_thumbnail_engine_generation(dummy_lesson, tmp_path):
    output_dir = tmp_path / "thumbnails"
    engine = ThumbnailEngine(str(output_dir))
    
    filepath = engine.generate_thumbnail(dummy_lesson)
    path = Path(filepath)
    
    assert path.exists()
    assert path.stat().st_size > 100
    assert path.suffix == ".png"
    
def test_thumbnail_template_selection(dummy_lesson, tmp_path):
    output_dir = tmp_path / "thumbnails"
    engine = ThumbnailEngine(str(output_dir))
    
    # "Beginner" difficulty should map to Beginner template
    template = engine.planner.plan(dummy_lesson)
    assert template.name == "Beginner"
    
    # Change difficulty and category
    dummy_lesson.difficulty = "Advanced"
    dummy_lesson.category = "Networking"
    template2 = engine.planner.plan(dummy_lesson)
    assert template2.name == "Networking"
