import pytest
import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.content import ContentRepository, ContentStatus, ContentStage, ContentJobCreate
from src.workflow.blueprint import BlueprintRepository, ScenePlanCreate
from src.workflow.config import config
import time

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_teardown():
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass
    # Initialize DB schemas
    ContentRepository()
    BlueprintRepository()
    yield
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass

@pytest.fixture
def reviewed_job():
    repo = ContentRepository()
    job = repo.create_job(
        ContentJobCreate(
            topic="Test Blueprint",
            difficulty="Beginner",
            duration="3 min",
            style="Tutorial",
            language="English"
        )
    )
    repo.update_job_content(job.id, "Title", "Hook", "Original Script", 100, "gemini-mock", 1.0)
    repo.update_job_review(job.id, "Reviewed Script", 95, 95, 95, 95, 95, "Notes", "gemini", 1.0)
    repo.apply_review_action(job.id, "accept")
    
    # Manually set status back to REVIEW_COMPLETED for testing enrichment (in real app, accepted might be SCRIPT_READY or similar, but for test we want to trigger enrichment from REVIEW_COMPLETED as per spec)
    repo.update_job_status(job.id, ContentStatus.REVIEW_COMPLETED, ContentStage.SCRIPT_REVIEWED)
    return repo.get_job(job.id)

def test_trigger_enrichment_not_found():
    response = client.post("/api/content/invalid-id/enrich")
    assert response.status_code == 404

def test_trigger_enrichment_wrong_status():
    repo = ContentRepository()
    job = repo.create_job(ContentJobCreate(topic="Test", difficulty="Beginner", duration="30 sec", style="Educational", language="EN"))
    response = client.post(f"/api/content/{job.id}/enrich")
    assert response.status_code == 400
    assert "REVIEW_COMPLETED" in response.json()["detail"]

@patch('dashboard.backend.api.content.GeminiClient')
def test_blueprint_generation_success(mock_gemini_class, reviewed_job):
    mock_instance = MagicMock()
    mock_gemini_class.return_value = mock_instance
    mock_instance.enrich_script.return_value = [
        {
            "scene_number": 1,
            "scene_title": "Intro",
            "scene_duration": "10s",
            "narration": "Hello world",
            "visual_prompt": "A globe",
            "animation_notes": "Spinning",
            "b_roll_notes": "None",
            "text_overlay": "Welcome",
            "keywords": ["world"],
            "transition": "Fade",
            "music_style": "Upbeat",
            "sound_effects": "Whoosh",
            "estimated_duration": "10s"
        }
    ]
    
    response = client.post(f"/api/content/{reviewed_job.id}/enrich")
    assert response.status_code == 200
    assert response.json()["success"] is True
    
    time.sleep(0.5)
    
    # Check DB state
    content_repo = ContentRepository()
    updated_job = content_repo.get_job(reviewed_job.id)
    assert updated_job.status == ContentStatus.PRODUCTION_READY
    
    # Check blueprint
    blueprint_repo = BlueprintRepository()
    scenes = blueprint_repo.get_blueprint(reviewed_job.id)
    assert len(scenes) == 1
    assert scenes[0].scene_title == "Intro"
    assert scenes[0].keywords == ["world"]

def test_crud_scenes(reviewed_job):
    # Setup initial scene
    blueprint_repo = BlueprintRepository()
    blueprint_repo.save_blueprint(reviewed_job.id, [
        ScenePlanCreate(
            scene_number=1, scene_title="Intro", scene_duration="10s", narration="Hi",
            visual_prompt="None", animation_notes="", b_roll_notes="", text_overlay="",
            keywords=[], transition="", music_style="", sound_effects="", estimated_duration="10s"
        )
    ])
    
    scenes = blueprint_repo.get_blueprint(reviewed_job.id)
    assert len(scenes) == 1
    scene_id = scenes[0].id
    
    # Test GET
    response = client.get(f"/api/content/{reviewed_job.id}/blueprint")
    assert response.status_code == 200
    assert len(response.json()["scenes"]) == 1
    
    # Test UPDATE
    response = client.put(f"/api/content/scenes/{scene_id}", json={"scene_title": "Updated Title"})
    assert response.status_code == 200
    
    scenes = blueprint_repo.get_blueprint(reviewed_job.id)
    assert scenes[0].scene_title == "Updated Title"
    
    # Test DELETE
    response = client.delete(f"/api/content/scenes/{scene_id}")
    assert response.status_code == 200
    assert len(blueprint_repo.get_blueprint(reviewed_job.id)) == 0
