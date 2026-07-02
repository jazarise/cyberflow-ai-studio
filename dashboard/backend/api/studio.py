from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any
from src.workflow.engine import workflow_engine

router = APIRouter()

class StartWorkflowRequest(BaseModel):
    template_name: str
    context: Dict[str, Any]

@router.post("/workflows/start")
async def start_workflow(req: StartWorkflowRequest):
    run_id = workflow_engine.start_workflow(req.template_name, req.context)
    return {"message": "Workflow started", "workflow_id": run_id}

@router.get("/workflows")
async def list_workflows():
    runs = workflow_engine.repo.get_all_workflow_runs()
    return {"runs": [r.dict() for r in runs]}

@router.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    run = workflow_engine.repo.get_workflow_run(workflow_id)
    if not run:
        raise HTTPException(status_code=404, detail="Workflow not found")
        
    steps = workflow_engine.repo.get_workflow_steps(workflow_id)
    logs = workflow_engine.repo.get_logs(workflow_id)
    
    return {
        "run": run.dict(),
        "steps": [s.dict() for s in steps],
        "logs": [l.dict() for l in logs]
    }

@router.get("/agents")
async def list_agents():
    agents = workflow_engine.repo.get_all_agents()
    return {"agents": [a.dict() for a in agents]}

@router.post("/agents/{agent_name}/execute")
async def execute_agent(agent_name: str, context: Dict[str, Any], background_tasks: BackgroundTasks):
    agent = workflow_engine._agent_registry.get(agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
        
    run_id = workflow_engine.start_workflow(agent_name, context)
    return {"message": f"Agent {agent_name} executed as standalone workflow", "workflow_id": run_id}
