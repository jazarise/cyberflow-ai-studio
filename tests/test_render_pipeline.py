import pytest
import os
from fastapi.testclient import TestClient
from dashboard.backend.main import app
from src.workflow.content import ContentRepository, ContentStatus, ContentStage, ContentJobCreate
from src.workflow.render import RenderRepository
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
    RenderRepository()
    yield
    if os.path.exists(config.db_path):
        try:
            os.remove(config.db_path)
        except:
            pass

@pytest.fixture
def assets_ready_job():
    repo = ContentRepository()
    job = repo.create_job(
        ContentJobCreate(
            topic="Test Render",
            difficulty="Beginner",
            duration="3 min",
            style="Tutorial",
            language="English"
        )
    )
    repo.update_job_status(job.id, ContentStatus.ASSETS_READY, ContentStage.ASSETS_GENERATED)
    return repo.get_job(job.id)

def test_trigger_render_wrong_status():
    repo = ContentRepository()
    job = repo.create_job(ContentJobCreate(topic="Test", difficulty="Beginner", duration="30 sec", style="Educational", language="EN"))
    response = client.post(f"/api/content/{job.id}/render")
    assert response.status_code == 400
    assert "ASSETS_READY" in response.json()["detail"]

def test_render_success(assets_ready_job):
    response = client.post(f"/api/content/{assets_ready_job.id}/render")
    assert response.status_code == 200
    assert response.json()["status"] == "RENDERING"
    
    # Wait for the mock provider to finish (loop goes up to 101 step 20, waiting 0.5s each = ~3 seconds total)
    time.sleep(3.5)
    
    # Check DB state
    content_repo = ContentRepository()
    updated_job = content_repo.get_job(assets_ready_job.id)
    assert updated_job.status == ContentStatus.VIDEO_READY
    
    # Fetch from API
    response = client.get(f"/api/content/{assets_ready_job.id}/render")
    assert response.status_code == 200
    render = response.json()["render"]
    assert render["status"] == "VIDEO_READY"
    assert "final_video.mp4" in render["output_path"]

def test_publish_success(assets_ready_job):
    # Setup job and render
    content_repo = ContentRepository()
    content_repo.update_job_status(assets_ready_job.id, ContentStatus.VIDEO_READY, ContentStage.VIDEO_RENDERED)
    
    render_repo = RenderRepository()
    from src.workflow.render import ContentRender
    render_repo.save_render(ContentRender(
        job_id=assets_ready_job.id,
        output_path="test.mp4",
        status="VIDEO_READY"
    ))
    
    # Trigger publish
    response = client.post(f"/api/content/{assets_ready_job.id}/publish", json={"visibility": "Public"})
    assert response.status_code == 200
    
    # Wait for mock publish (1s sleep)
    time.sleep(1.5)
    
    updated_job = content_repo.get_job(assets_ready_job.id)
    assert updated_job.status == ContentStatus.PUBLISHED
    
    response = client.get(f"/api/content/{assets_ready_job.id}/render")
    render = response.json()["render"]
    assert render["status"] == "PUBLISHED"
    assert render["youtube_url"].startswith("https://youtube.com/")
    assert render["visibility"] == "Public"
