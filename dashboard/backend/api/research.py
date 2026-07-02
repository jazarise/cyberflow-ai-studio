from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, List
from src.workflow.content import ContentRepository, ContentStatus, ContentStage
from src.workflow.research import ResearchRepository, KnowledgeChunk, FactCheckResult
from src.ai.client import GeminiClient
from dashboard.backend.websocket.manager import manager
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Research"])

async def run_research_task(job_id: str, content_repo: ContentRepository, research_repo: ResearchRepository):
    job = content_repo.get_job(job_id)
    if not job:
        return
        
    try:
        content_repo.update_job_status(job_id, ContentStatus.RESEARCHING, ContentStage.RESEARCH_STARTED)
        await manager.broadcast({
            "event": "RESEARCH_STARTED",
            "data": {"job_id": job_id, "status": "RESEARCHING"}
        })
        
        ai_client = GeminiClient()
        chunks = ai_client.perform_research(job.topic)
        
        for c in chunks:
            chunk = KnowledgeChunk(
                topic=c["topic"],
                category=c["category"],
                content=c["content"],
                source=c["source"],
                confidence_score=c["confidence_score"]
            )
            research_repo.save_knowledge(chunk)
            
        content_repo.update_job_status(job_id, ContentStatus.RESEARCH_COMPLETED, ContentStage.KNOWLEDGE_BUILT)
        
        await manager.broadcast({
            "event": "RESEARCH_COMPLETED",
            "data": {"job_id": job_id, "status": "RESEARCH_COMPLETED", "chunks_extracted": len(chunks)}
        })
        
    except Exception as e:
        logger.error(f"Research failed for job {job_id}: {str(e)}")
        content_repo.update_job_status(job_id, ContentStatus.RESEARCH_FAILED, ContentStage.RESEARCH_STARTED)
        await manager.broadcast({
            "event": "RESEARCH_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "RESEARCH_FAILED"}
        })

@router.post("/{job_id}/collect")
async def trigger_research(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    research_repo = ResearchRepository()
    
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.QUEUED, ContentStatus.RESEARCH_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be QUEUED to start research. Current state: {job.status}")
        
    background_tasks.add_task(run_research_task, job_id, content_repo, research_repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "RESEARCHING",
        "message": "Research started."
    }

async def run_verification_task(job_id: str, content_repo: ContentRepository, research_repo: ResearchRepository):
    job = content_repo.get_job(job_id)
    if not job or not job.script:
        return
        
    try:
        content_repo.update_job_status(job_id, ContentStatus.VERIFYING_FACTS, ContentStage.FACT_VERIFICATION_STARTED)
        await manager.broadcast({
            "event": "FACT_VERIFICATION_STARTED",
            "data": {"job_id": job_id, "status": "VERIFYING_FACTS"}
        })
        
        ai_client = GeminiClient()
        knowledge = research_repo.get_knowledge_for_topic(job.topic)
        chunks_dict = [c.model_dump() for c in knowledge]
        
        results = ai_client.verify_facts(job.script, chunks_dict)
        
        has_hallucinations = False
        for r in results:
            fc = FactCheckResult(
                job_id=job_id,
                statement=r["statement"],
                is_supported=r["is_supported"],
                confidence_score=r["confidence_score"],
                matched_sources=r["matched_sources"],
                explanation=r["explanation"]
            )
            research_repo.save_fact_check(fc)
            if not fc.is_supported:
                has_hallucinations = True
                
        content_repo.update_job_status(job_id, ContentStatus.VERIFICATION_COMPLETED, ContentStage.FACT_VERIFICATION_COMPLETED)
        
        await manager.broadcast({
            "event": "FACT_VERIFICATION_COMPLETED",
            "data": {"job_id": job_id, "status": "VERIFICATION_COMPLETED", "has_hallucinations": has_hallucinations}
        })
        
    except Exception as e:
        logger.error(f"Verification failed for job {job_id}: {str(e)}")
        content_repo.update_job_status(job_id, ContentStatus.VERIFICATION_FAILED, ContentStage.FACT_VERIFICATION_STARTED)
        await manager.broadcast({
            "event": "VERIFICATION_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "VERIFICATION_FAILED"}
        })

@router.post("/{job_id}/verify")
async def trigger_verification(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    research_repo = ResearchRepository()
    
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.SCRIPT_READY, ContentStatus.VERIFICATION_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be SCRIPT_READY to verify. Current state: {job.status}")
        
    background_tasks.add_task(run_verification_task, job_id, content_repo, research_repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "VERIFYING_FACTS",
        "message": "Fact verification started."
    }

@router.get("/knowledge/{topic}")
async def get_knowledge(topic: str) -> Dict[str, Any]:
    repo = ResearchRepository()
    chunks = repo.get_knowledge_for_topic(topic)
    return {"success": True, "topic": topic, "knowledge": [c.model_dump() for c in chunks]}

@router.get("/{job_id}/fact-checks")
async def get_fact_checks(job_id: str) -> Dict[str, Any]:
    repo = ResearchRepository()
    checks = repo.get_fact_checks(job_id)
    return {"success": True, "job_id": job_id, "fact_checks": [c.model_dump() for c in checks]}
