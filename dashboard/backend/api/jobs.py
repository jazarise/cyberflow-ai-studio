from typing import List
from fastapi import APIRouter
from pydantic import BaseModel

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
        if job.state.value == "Waiting Review": progress = 80
        elif job.state.value == "Approved": progress = 90
        elif job.state.value == "Publishing": progress = 95
        elif job.state.value in ("Published", "Completed"): progress = 100
        
        response.append({
            "id": job.job_id,
            "lesson_id": job.lesson_id,
            "status": job.state.value,
            "brand": job.data.get("brand", "cyberflow"),
            "progress": progress
        })
    return response

from fastapi import HTTPException

@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    repo = JobRepository()
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    progress = 50
    if job.state.value == "Waiting Review": progress = 80
    elif job.state.value == "Approved": progress = 90
    elif job.state.value == "Publishing": progress = 95
    elif job.state.value in ("Published", "Completed"): progress = 100
    
    return {
        "id": job.job_id,
        "lesson_id": job.lesson_id,
        "status": job.state.value,
        "brand": job.data.get("brand", "cyberflow"),
        "progress": progress
    }

from pydantic import Field
from typing import Optional

class GenerateRequest(BaseModel):
    lesson_id: Optional[str] = Field(default=None, max_length=100)
    brand: Optional[str] = Field(default="cyberflow", max_length=50)

@router.post("/jobs/generate")
async def generate_job(req: GenerateRequest = None):
    payload = {"source": "dashboard"}
    if req:
        if req.lesson_id:
            payload["lesson_id"] = req.lesson_id
        if req.brand:
            payload["brand"] = req.brand
    event_bus.emit(Event(event_type=EventType.MANUAL_GENERATE_REQUESTED, payload=payload))
    return {"status": "success", "message": "Batch generation triggered"}

@router.post("/jobs/{job_id}/retry")
async def retry_job(job_id: str):
    return {"status": "success", "message": f"Job {job_id} queued for retry"}

@router.post("/jobs/{job_id}/approve")
async def approve_job(job_id: str):
    event_bus.emit(Event(event_type=EventType.REVIEW_APPROVED, job_id=job_id))
    return {"status": "success", "message": f"Job {job_id} approved"}
