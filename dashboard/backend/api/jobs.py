from typing import List
from fastapi import APIRouter
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))
from src.workflow.jobs import JobRepository
from src.workflow.events import event_bus, Event, EventType

router = APIRouter()

class JobResponse(BaseModel):
    id: str
    lesson_id: str
    status: str
    brand: str
    progress: int

@router.get("/jobs", response_model=List[JobResponse])
async def get_jobs():
    repo = JobRepository()
    active_jobs = repo.get_active_jobs()
    
    response = []
    for job in active_jobs:
        # Simple progress heuristic
        progress = 50
        if job.state.value == "WAITING_REVIEW": progress = 80
        elif job.state.value == "APPROVED": progress = 90
        elif job.state.value == "PUBLISHING": progress = 95
        elif job.state.value == "PUBLISHED": progress = 100
        
        response.append({
            "id": job.job_id,
            "lesson_id": job.lesson_id,
            "status": job.state.value,
            "brand": job.data.get("brand", "cyberflow"),
            "progress": progress
        })
    return response

@router.post("/jobs/{job_id}/retry")
async def retry_job(job_id: str):
    return {"status": "success", "message": f"Job {job_id} queued for retry"}

@router.post("/jobs/{job_id}/approve")
async def approve_job(job_id: str):
    event_bus.emit(Event(event_type=EventType.REVIEW_APPROVED, job_id=job_id))
    return {"status": "success", "message": f"Job {job_id} approved"}
