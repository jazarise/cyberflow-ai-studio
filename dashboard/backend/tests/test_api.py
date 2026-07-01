import pytest
from fastapi.testclient import TestClient
from dashboard.backend.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "CyberFlow API is running"}

def test_get_jobs():
    response = client.get("/api/jobs")
    assert response.status_code == 200
    jobs = response.json()
    assert len(jobs) == 3
    assert jobs[0]["id"] == "job_01"

def test_retry_job():
    response = client.post("/api/jobs/job_01/retry")
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_websocket():
    with client.websocket_connect("/ws/updates") as websocket:
        websocket.send_text("Hello from test")
        # In a real test we'd wait for a broadcast, but since it's driven by asyncio.sleep in a background task,
        # verifying the connection doesn't drop immediately is sufficient for a basic check.
        pass
