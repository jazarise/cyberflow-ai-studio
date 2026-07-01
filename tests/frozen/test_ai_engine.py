import pytest
import os
from pathlib import Path
from unittest.mock import MagicMock
from src.curriculum.models import Lesson
from src.ai import AIGenerator, ScriptContent, StoryboardContent, MetadataContent, ContentPackage
from src.ai.schemas import Scene
from src.ai.validator import ValidationError

@pytest.fixture
def dummy_lesson():
    return Lesson(
        id=1,
        series="Networking Fundamentals",
        title="What is Networking?",
        category="Theory",
        difficulty="Beginner",
        estimated_duration_seconds=30,
        objective="Understand basics of networking."
    )

@pytest.fixture
def mock_generator(tmp_path):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    
    # Create dummy prompt files
    (prompts_dir / "system.md").write_text("system")
    (prompts_dir / "script.md").write_text("script")
    (prompts_dir / "storyboard.md").write_text("storyboard")
    (prompts_dir / "metadata.md").write_text("metadata")
    
    output_dir = tmp_path / "output"
    
    # Mock api_key to bypass env check
    generator = AIGenerator(str(prompts_dir), str(output_dir), api_key="test_key")
    
    # Mock the client
    mock_client = MagicMock()
    generator.client = mock_client
    return generator

def test_successful_generation(mock_generator, dummy_lesson):
    # Setup mock returns in order: Script, Storyboard, Metadata
    mock_script = ScriptContent(
        hook="Hook!",
        narration="This is a test narration that is sufficiently long. " * 10  # ~80 words (target: 45-90 for 30s)
    )
    mock_storyboard = StoryboardContent(
        scenes=[Scene(description="desc", visual_prompt="prompt", narration_snippet="snippet")]
    )
    mock_metadata = MetadataContent(
        youtube_title="Title",
        youtube_description="Desc",
        instagram_caption="Caption",
        hashtags=["#tag"],
        cta="Click here",
        keywords=["keyword"]
    )
    
    # generate_structured_output is called 3 times
    mock_generator.client.generate_structured_output.side_effect = [
        mock_script,
        mock_storyboard,
        mock_metadata
    ]
    
    package = mock_generator.generate_content_package(dummy_lesson)
    
    assert package.lesson_id == dummy_lesson.id
    assert package.script.hook == "Hook!"
    assert len(package.storyboard.scenes) == 1
    assert package.metadata.youtube_title == "Title"
    
    # Check if saved
    output_file = Path(mock_generator.output_dir) / "lesson_1_package.json"
    assert output_file.exists()

def test_validation_failure_script_too_short(mock_generator, dummy_lesson):
    mock_script = ScriptContent(
        hook="Hook!",
        narration="Too short."
    )
    mock_storyboard = StoryboardContent(
        scenes=[Scene(description="desc", visual_prompt="prompt", narration_snippet="snippet")]
    )
    mock_metadata = MetadataContent(
        youtube_title="Title",
        youtube_description="Desc",
        instagram_caption="Caption",
        hashtags=["#tag"],
        cta="Click here",
        keywords=["keyword"]
    )
    
    mock_generator.client.generate_structured_output.side_effect = [
        mock_script,
        mock_storyboard,
        mock_metadata
    ]
    
    with pytest.raises(ValidationError, match="Script is too short"):
        mock_generator.generate_content_package(dummy_lesson)
