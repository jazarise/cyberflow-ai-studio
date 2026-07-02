import pytest
import os
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.content import ContentRepository, ContentStatus, ContentStage, ContentJobCreate
from src.workflow.blueprint import BlueprintRepository, ScenePlanCreate
from src.workflow.asset import AssetRepository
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
    AssetRepository()
    yield
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass

@pytest.fixture
def production_ready_job():
    repo = ContentRepository()
    job = repo.create_job(
        ContentJobCreate(
            topic="Test Assets",
            difficulty="Beginner",
            duration="3 min",
            style="Tutorial",
            language="English"
        )
    )
    repo.update_job_status(job.id, ContentStatus.PRODUCTION_READY, ContentStage.BLUEPRINT_GENERATED)
    
    blueprint_repo = BlueprintRepository()
    blueprint_repo.save_blueprint(job.id, [
        ScenePlanCreate(
            scene_number=1, scene_title="Intro", scene_duration="10s", narration="Hi",
            visual_prompt="None", animation_notes="", b_roll_notes="", text_overlay="",
            keywords=[], transition="", music_style="", sound_effects="", estimated_duration="10s"
        ),
        ScenePlanCreate(
            scene_number=2, scene_title="Body", scene_duration="10s", narration="Middle",
            visual_prompt="None", animation_notes="", b_roll_notes="", text_overlay="",
            keywords=[], transition="", music_style="", sound_effects="", estimated_duration="10s"
        )
    ])
    
    return repo.get_job(job.id)

def test_trigger_asset_generation_wrong_status():
    repo = ContentRepository()
    job = repo.create_job(ContentJobCreate(topic="Test", difficulty="Beginner", duration="30 sec", style="Educational", language="EN"))
    response = client.post(f"/api/content/{job.id}/generate-assets")
    assert response.status_code == 400
    assert "PRODUCTION_READY" in response.json()["detail"]

def test_asset_generation_success(production_ready_job):
    response = client.post(f"/api/content/{production_ready_job.id}/generate-assets")
    assert response.status_code == 200
    assert response.json()["success"] is True
    
    # Wait for the mock provider to finish (2 scenes * (0.5+0.8+0.2) = 3 seconds total)
    # Give it 4 seconds just to be safe
    time.sleep(4.0)
    
    # Check DB state
    content_repo = ContentRepository()
    updated_job = content_repo.get_job(production_ready_job.id)
    assert updated_job.status == ContentStatus.ASSETS_READY
    
    # Check assets
    asset_repo = AssetRepository()
    assets = asset_repo.get_assets_by_job(production_ready_job.id)
    
    # 2 scenes * 3 assets per scene = 6 assets
    assert len(assets) == 6
    
    # Validate types
    asset_types = [a.asset_type for a in assets]
    assert asset_types.count("voice") == 2
    assert asset_types.count("image") == 2
    assert asset_types.count("subtitle") == 2
    
    # Fetch from API
    response = client.get(f"/api/content/{production_ready_job.id}/assets")
    assert response.status_code == 200
    assert len(response.json()["assets"]) == 6
