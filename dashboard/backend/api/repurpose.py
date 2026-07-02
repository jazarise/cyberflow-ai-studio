from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from src.workflow.content import ContentRepository, ContentStatus, ContentStage
from src.workflow.repurpose import RepurposeRepository, MasterContent, ContentVariant
from src.ai.client import GeminiClient

router = APIRouter()
content_repo = ContentRepository()
repurpose_repo = RepurposeRepository()

def generate_master_content_task(job_id: str):
    job = content_repo.get_job(job_id)
    if not job:
        return
    
    if not job.script and not job.reviewed_script:
        content_repo.update_job_status(job_id, ContentStatus.REPURPOSE_FAILED)
        return

    try:
        content_repo.update_job_status(job_id, ContentStatus.REPURPOSING, ContentStage.MASTER_CONTENT_GENERATING)
        
        client = GeminiClient()
        source_script = job.reviewed_script if job.reviewed_script else job.script
        
        master_dict = client.generate_master_content(source_script)
        
        mc = MasterContent(
            job_id=job_id,
            title=master_dict.get('title', job.title or "Untitled"),
            summary=master_dict.get('summary', ""),
            learning_objectives=master_dict.get('learning_objectives', []),
            sections=master_dict.get('sections', []),
            examples=master_dict.get('examples', []),
            commands=master_dict.get('commands', []),
            diagrams=master_dict.get('diagrams', []),
            quiz=master_dict.get('quiz', []),
            references=master_dict.get('references', []),
            keywords=master_dict.get('keywords', []),
            difficulty=job.difficulty.value,
            duration=job.duration.value
        )
        
        repurpose_repo.save_master_content(mc)
        content_repo.update_job_status(job_id, ContentStatus.REPURPOSE_COMPLETED, ContentStage.MASTER_CONTENT_GENERATED)
        
    except Exception as e:
        print(f"Master content generation failed for {job_id}: {e}")
        content_repo.update_job_status(job_id, ContentStatus.REPURPOSE_FAILED)

def generate_variant_task(job_id: str, variant_type: str):
    mc = repurpose_repo.get_master_content(job_id)
    if not mc:
        return
    
    try:
        client = GeminiClient()
        variant_content = client.generate_variant(mc.model_dump(), variant_type)
        
        variant = ContentVariant(
            job_id=job_id,
            variant_type=variant_type,
            status="READY",
            content=variant_content
        )
        
        repurpose_repo.save_variant(variant)
    except Exception as e:
        print(f"Variant generation failed for {job_id} ({variant_type}): {e}")
        variant = ContentVariant(
            job_id=job_id,
            variant_type=variant_type,
            status="FAILED",
            content=f"Generation failed: {str(e)}"
        )
        repurpose_repo.save_variant(variant)

def generate_all_variants_task(job_id: str):
    variants = ["shorts", "blog", "carousel", "linkedin", "twitter", "telegram", "pdf", "flashcards", "quiz"]
    content_repo.update_job_status(job_id, ContentStatus.REPURPOSING, ContentStage.VARIANTS_GENERATING)
    
    for v in variants:
        generate_variant_task(job_id, v)
        
    content_repo.update_job_status(job_id, ContentStatus.REPURPOSE_COMPLETED, ContentStage.VARIANTS_GENERATED)

@router.post("/{job_id}/master")
async def start_master_content(job_id: str, background_tasks: BackgroundTasks):
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    background_tasks.add_task(generate_master_content_task, job_id)
    return {"message": "Master content generation started"}

@router.post("/{job_id}/all")
async def start_all_variants(job_id: str, background_tasks: BackgroundTasks):
    mc = repurpose_repo.get_master_content(job_id)
    if not mc:
        raise HTTPException(status_code=404, detail="Master content not found. Generate it first.")
        
    background_tasks.add_task(generate_all_variants_task, job_id)
    return {"message": "All variants generation started"}

@router.post("/{job_id}/{variant_type}")
async def start_single_variant(job_id: str, variant_type: str, background_tasks: BackgroundTasks):
    mc = repurpose_repo.get_master_content(job_id)
    if not mc:
        raise HTTPException(status_code=404, detail="Master content not found. Generate it first.")
        
    background_tasks.add_task(generate_variant_task, job_id, variant_type)
    return {"message": f"{variant_type} generation started"}

@router.get("/{job_id}")
async def get_repurposed_content(job_id: str):
    mc = repurpose_repo.get_master_content(job_id)
    if not mc:
        raise HTTPException(status_code=404, detail="No master content found")
        
    variants = repurpose_repo.get_variants(job_id)
    return {
        "master_content": mc,
        "variants": variants
    }
