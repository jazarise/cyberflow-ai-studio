import pytest
import os
from unittest.mock import MagicMock, patch
from pathlib import Path
from src.video import VideoEngine, VeoProvider
from src.ai.schemas import ContentPackage, ScriptContent, StoryboardContent, MetadataContent, Scene

@pytest.fixture
def dummy_package():
    return ContentPackage(
        lesson_id="1",
        script=ScriptContent(title="Title", hook="Hook", body=["Body"], cta="CTA", keywords=["tag"], visuals=["visual"]),
        storyboard=StoryboardContent(
            scenes=[
                Scene(description="desc1", visual_prompt="prompt1", narration_snippet="snip1"),
                Scene(description="desc2", visual_prompt="prompt2", narration_snippet="snip2")
            ]
        ),
        metadata=MetadataContent(
            youtube_title="Title",
            youtube_description="Desc",
            instagram_caption="Caption",
            hashtags=["#tag"],
            cta="cta",
            keywords=["keyword"]
        )
    )

@pytest.fixture
def engine(tmp_path):
    output_dir = tmp_path / "output"
    return VideoEngine(str(output_dir))

def test_engine_successful_generation(engine, dummy_package):
    # Mock Provider
    engine.provider = MagicMock(spec=VeoProvider)
    engine.provider.submit_job.side_effect = ["job1", "job2"]
    engine.provider.get_job_status.return_value = "DONE"
    
    # Mock download to actually create a small dummy file so validation passes
    def mock_download(job_id, output_path):
        with open(output_path, "wb") as f:
            f.write(b"dummy video data 1234567890") # At least 10 bytes for validator
        return True
    
    engine.provider.download_video.side_effect = mock_download
    
    # Mock Renderer (so we don't need ffmpeg installed on CI)
    def mock_stitch(scene_files, final_path):
        with open(final_path, "wb") as f:
            f.write(b"stitched video data 1234567890")
    
    engine.renderer.stitch_scenes = mock_stitch

    final_path = engine.generate_video(dummy_package)
    
    assert Path(final_path).exists()
    assert Path(final_path).stat().st_size >= 10
    assert engine.provider.submit_job.call_count == 2
    assert engine.provider.download_video.call_count == 2
