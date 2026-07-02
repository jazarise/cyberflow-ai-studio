from fastapi import APIRouter, HTTPException, Depends, Header, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from src.platform.db import EnterpriseRepository
from src.workflow.engine import workflow_engine

router = APIRouter()
repo = EnterpriseRepository()

# --- Middleware/Auth ---
async def verify_api_key(x_api_key: str = Header(...)):
    key_record = repo.get_api_key(x_api_key)
    if not key_record:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    # Update usage
    repo.update_api_key_usage(x_api_key)
    return key_record

# --- Models ---
class CreateJobRequest(BaseModel):
    template_name: str
    context: Dict[str, Any]

class WebhookRequest(BaseModel):
    url: str
    events: List[str]

# --- Endpoints ---

@router.post("/content")
async def create_content_job(req: CreateJobRequest, api_key = Depends(verify_api_key)):
    """Start a new content production workflow."""
    run_id = workflow_engine.start_workflow(req.template_name, req.context)
    return {"message": "Job accepted", "job_id": run_id}

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str, api_key = Depends(verify_api_key)):
    run = workflow_engine.repo.get_workflow_run(job_id)
    if not run:
        raise HTTPException(status_code=404, detail="Job not found")
        
    return {
        "job_id": run.id,
        "status": run.status,
        "template": run.template_name,
        "result": run.context
    }
    
@router.post("/webhooks")
async def register_webhook(req: WebhookRequest, api_key = Depends(verify_api_key)):
    from src.platform.db import Webhook
    hook = Webhook(org_id=api_key.org_id, url=req.url, events=req.events)
    repo.create_webhook(hook)
    return {"message": "Webhook registered successfully", "id": hook.id}
