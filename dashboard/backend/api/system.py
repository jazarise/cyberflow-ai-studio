from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, List
from pydantic import BaseModel
from src.workflow.system import SystemOperations

router = APIRouter(tags=["System"])
ops = SystemOperations()

@router.get("/health")
async def get_health() -> Dict[str, Any]:
    health = ops.get_health()
    if health["status"] == "degraded":
        # Usually 503 is for unready, but we'll use 200 with degraded status for MVP
        pass
    return health

@router.get("/metrics")
async def get_metrics() -> Dict[str, Any]:
    return ops.get_metrics()

@router.get("/status")
async def get_status() -> Dict[str, Any]:
    health = ops.get_health()
    metrics = ops.get_metrics()
    return {
        "health": health,
        "metrics": metrics
    }

@router.post("/backup")
async def create_backup(background_tasks: BackgroundTasks) -> Dict[str, Any]:
    # In a real system, you'd run this async. For MVP, sqlite backup is fast enough synchronously.
    result = ops.create_backup()
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    return result

@router.get("/backups")
async def list_backups() -> Dict[str, Any]:
    return {"success": True, "backups": ops.list_backups()}
