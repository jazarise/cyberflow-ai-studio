from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from typing import List, Dict, Any
from src.workflow.content import ContentRepository, ContentJobCreate, ContentJob, ContentStatus, ContentStage
from src.ai.client import GeminiClient
from dashboard.backend.websocket.manager import manager

router = APIRouter()

async def run_generation_task(job_id: str, repo: ContentRepository):
    job = repo.get_job(job_id)
    if not job:
        return
        
    try:
        # 1. Update status
        repo.update_job_status(job_id, ContentStatus.GENERATING_SCRIPT, ContentStage.SCRIPT_GENERATING)
        await manager.broadcast({
            "event": "SCRIPT_GENERATION_STARTED",
            "data": {"job_id": job_id, "status": "GENERATING_SCRIPT"}
        })
        
        # 2. Build Prompt
        prompt = f"""You are an expert cybersecurity educator.
        
Topic: {job.topic}
Audience: {job.difficulty.value}
Duration: {job.duration.value}
Style: {job.style.value}
Language: {job.language}

Create a technically accurate YouTube lesson.
Output:
1. Title
2. Hook
3. Introduction
4. Main Explanation
5. Real-world Example
6. Summary
7. Outro

Use simple language while remaining technically correct.
"""
        
        # 3. Generate Content
        ai_client = GeminiClient()
        result = ai_client.generate_script(prompt)
        
        # 4. Save to DB
        repo.update_job_content(
            job_id=job_id,
            title=result["title"],
            hook=result["hook"],
            script=result["script"],
            token_usage=result["token_usage"],
            model=result["model"],
            generation_time=result["generation_time"]
        )
        
        # 5. Broadcast Success
        await manager.broadcast({
            "event": "SCRIPT_GENERATION_COMPLETED",
            "data": {"job_id": job_id, "status": "SCRIPT_READY"}
        })
        
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Generation failed for job {job_id}: {str(e)}")
        repo.update_job_status(job_id, ContentStatus.SCRIPT_FAILED, ContentStage.SCRIPT_GENERATING)
        await manager.broadcast({
            "event": "SCRIPT_GENERATION_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "SCRIPT_FAILED"}
        })

@router.post("/content/{job_id}/generate")
async def trigger_content_generation(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    repo = ContentRepository()
    job = repo.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.RESEARCH_COMPLETED, ContentStatus.SCRIPT_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be RESEARCH_COMPLETED. Current state: {job.status}")
        
    # Queue the long-running task to not block the API request
    background_tasks.add_task(run_generation_task, job_id, repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "GENERATING_SCRIPT",
        "message": "Script generation triggered successfully."
    }

async def run_review_task(job_id: str, repo: ContentRepository):
    job = repo.get_job(job_id)
    if not job or not job.script:
        return
        
    try:
        # 1. Update status
        repo.update_job_status(job_id, ContentStatus.REVIEWING_SCRIPT, ContentStage.SCRIPT_REVIEWING)
        await manager.broadcast({
            "event": "SCRIPT_REVIEW_STARTED",
            "data": {"job_id": job_id, "status": "REVIEWING_SCRIPT"}
        })
        
        # 2. Generate Review
        ai_client = GeminiClient()
        result = ai_client.review_script(job.script)
        
        # 3. Save to DB
        repo.update_job_review(
            job_id=job_id,
            reviewed_script=result["revised_script"],
            technical_score=result["technical_score"],
            grammar_score=result["grammar_score"],
            engagement_score=result["engagement_score"],
            education_score=result["education_score"],
            overall_score=result["overall_score"],
            review_notes=result["review_notes"],
            review_model=result["review_model"],
            review_time=result["review_time"]
        )
        
        # 4. Broadcast Success
        await manager.broadcast({
            "event": "SCRIPT_REVIEW_COMPLETED",
            "data": {"job_id": job_id, "status": "REVIEW_COMPLETED"}
        })
        
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Review failed for job {job_id}: {str(e)}")
        repo.update_job_status(job_id, ContentStatus.REVIEW_FAILED, ContentStage.SCRIPT_REVIEWING)
        await manager.broadcast({
            "event": "SCRIPT_REVIEW_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "REVIEW_FAILED"}
        })

@router.post("/content/{job_id}/review")
async def trigger_content_review(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    repo = ContentRepository()
    job = repo.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.VERIFICATION_COMPLETED, ContentStatus.REVIEW_FAILED, ContentStatus.REVIEW_COMPLETED):
        raise HTTPException(status_code=400, detail=f"Job must be ready for review (VERIFICATION_COMPLETED). Current state: {job.status}")
        
    if not job.script:
        raise HTTPException(status_code=400, detail="Original script is empty.")
        
    background_tasks.add_task(run_review_task, job_id, repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "REVIEWING_SCRIPT",
        "message": "Script review triggered successfully."
    }

from pydantic import BaseModel

class ReviewActionRequest(BaseModel):
    action: str  # 'accept', 'reject'
    modified_script: str | None = None

@router.post("/content/{job_id}/review/action")
async def apply_review_action(job_id: str, request: ReviewActionRequest) -> Dict[str, Any]:
    repo = ContentRepository()
    job = repo.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if request.action not in ['accept', 'reject']:
        raise HTTPException(status_code=400, detail="Invalid action")
        
    repo.apply_review_action(job_id, request.action, request.modified_script)
    
    # Broadcast update so UI refreshes
    await manager.broadcast({
        "event": "SCRIPT_REVIEW_ACTION",
        "data": {"job_id": job_id, "action": request.action}
    })
    
    return {
        "success": True,
        "message": f"Review action '{request.action}' applied successfully."
    }

from src.workflow.blueprint import BlueprintRepository, ScenePlanCreate

async def run_enrichment_task(job_id: str, content_repo: ContentRepository, blueprint_repo: BlueprintRepository):
    job = content_repo.get_job(job_id)
    if not job or not job.script:
        return
        
    try:
        # 1. Update status
        content_repo.update_job_status(job_id, ContentStatus.GENERATING_PRODUCTION_PLAN, ContentStage.BLUEPRINT_GENERATING)
        await manager.broadcast({
            "event": "PRODUCTION_PLAN_STARTED",
            "data": {"job_id": job_id, "status": "GENERATING_PRODUCTION_PLAN"}
        })
        
        # 2. Enrich Content
        ai_client = GeminiClient()
        # Ensure we enrich the approved script (which is saved in 'script' upon acceptance, or just use 'script' directly if it was never reviewed, though REVIEW_COMPLETED requires it)
        result = ai_client.enrich_script(job.script)
        
        # Parse into ScenePlanCreate models
        scene_plans = [ScenePlanCreate(**scene_dict) for scene_dict in result]
        
        # 3. Save to DB
        blueprint_repo.save_blueprint(job_id, scene_plans)
        
        # 4. Update status to READY
        content_repo.update_job_status(job_id, ContentStatus.PRODUCTION_READY, ContentStage.BLUEPRINT_GENERATED)
        
        # 5. Broadcast Success
        await manager.broadcast({
            "event": "PRODUCTION_PLAN_COMPLETED",
            "data": {"job_id": job_id, "status": "PRODUCTION_READY", "scene_count": len(scene_plans)}
        })
        
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Enrichment failed for job {job_id}: {str(e)}")
        content_repo.update_job_status(job_id, ContentStatus.PRODUCTION_PLAN_FAILED, ContentStage.BLUEPRINT_GENERATING)
        await manager.broadcast({
            "event": "PRODUCTION_PLAN_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "PRODUCTION_PLAN_FAILED"}
        })

@router.post("/content/{job_id}/enrich")
async def trigger_content_enrichment(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    blueprint_repo = BlueprintRepository()
    job = content_repo.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.REVIEW_COMPLETED, ContentStatus.PRODUCTION_PLAN_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be REVIEW_COMPLETED to enrich. Current state: {job.status}")
        
    background_tasks.add_task(run_enrichment_task, job_id, content_repo, blueprint_repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "GENERATING_PRODUCTION_PLAN",
        "message": "Content enrichment triggered successfully."
    }

@router.get("/content/{job_id}/blueprint")
async def get_blueprint(job_id: str) -> Dict[str, Any]:
    repo = BlueprintRepository()
    scenes = repo.get_blueprint(job_id)
    return {"success": True, "job_id": job_id, "scenes": [s.dict() for s in scenes]}

@router.put("/content/scenes/{scene_id}")
async def update_scene(scene_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    repo = BlueprintRepository()
    repo.update_scene(scene_id, updates)
    return {"success": True, "message": "Scene updated successfully."}

@router.delete("/content/scenes/{scene_id}")
async def delete_scene(scene_id: str) -> Dict[str, Any]:
    repo = BlueprintRepository()
    repo.delete_scene(scene_id)
    return {"success": True, "message": "Scene deleted successfully."}

@router.post("/content/{job_id}/blueprint/approve")
async def approve_blueprint(job_id: str) -> Dict[str, Any]:
    # Ensure it is currently ready
    content_repo = ContentRepository()
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    # For MVP just return success, we could add a flag, but we check PRODUCTION_READY below anyway
    return {"success": True, "message": "Blueprint approved for asset generation."}

from src.workflow.asset import AssetRepository, MockAssetProvider

async def run_asset_generation_task(job_id: str, content_repo: ContentRepository, blueprint_repo: BlueprintRepository, asset_repo: AssetRepository):
    job = content_repo.get_job(job_id)
    if not job:
        return
        
    try:
        # 1. Update status
        content_repo.update_job_status(job_id, ContentStatus.GENERATING_ASSETS, ContentStage.ASSETS_GENERATING)
        await manager.broadcast({
            "event": "ASSET_GENERATION_STARTED",
            "data": {"job_id": job_id, "status": "GENERATING_ASSETS"}
        })
        
        provider = MockAssetProvider()
        scenes = blueprint_repo.get_blueprint(job_id)
        
        # Clear old assets if regenerating all
        asset_repo.clear_assets(job_id)
        
        generated_count = 0
        total_assets_to_gen = len(scenes) * 3
        
        for scene in scenes:
            # Generate Voice
            voice_asset = provider.generate_voice(scene)
            asset_repo.save_asset(voice_asset)
            generated_count += 1
            await manager.broadcast({
                "event": "VOICE_READY",
                "data": {"job_id": job_id, "scene_number": scene.scene_number, "progress": (generated_count/total_assets_to_gen)*100}
            })
            
            # Generate Image
            image_asset = provider.generate_image(scene)
            asset_repo.save_asset(image_asset)
            generated_count += 1
            await manager.broadcast({
                "event": "IMAGE_READY",
                "data": {"job_id": job_id, "scene_number": scene.scene_number, "progress": (generated_count/total_assets_to_gen)*100}
            })
            
            # Generate Subtitles
            sub_asset = provider.generate_subtitles(scene)
            asset_repo.save_asset(sub_asset)
            generated_count += 1
            await manager.broadcast({
                "event": "SUBTITLES_READY",
                "data": {"job_id": job_id, "scene_number": scene.scene_number, "progress": (generated_count/total_assets_to_gen)*100}
            })
            
        # 4. Update status to READY
        content_repo.update_job_status(job_id, ContentStatus.ASSETS_READY, ContentStage.ASSETS_GENERATED)
        
        # 5. Broadcast Success
        await manager.broadcast({
            "event": "ASSET_GENERATION_COMPLETED",
            "data": {"job_id": job_id, "status": "ASSETS_READY", "assets_generated": generated_count}
        })
        
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Asset generation failed for job {job_id}: {str(e)}")
        content_repo.update_job_status(job_id, ContentStatus.ASSET_GENERATION_FAILED, ContentStage.ASSETS_GENERATING)
        await manager.broadcast({
            "event": "ASSET_GENERATION_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "ASSET_GENERATION_FAILED"}
        })

@router.post("/content/{job_id}/generate-assets")
async def trigger_asset_generation(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    blueprint_repo = BlueprintRepository()
    asset_repo = AssetRepository()
    
    job = content_repo.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.PRODUCTION_READY, ContentStatus.ASSET_GENERATION_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be PRODUCTION_READY. Current state: {job.status}")
        
    background_tasks.add_task(run_asset_generation_task, job_id, content_repo, blueprint_repo, asset_repo)
    
    return {
        "success": True,
        "job_id": job_id,
        "status": "GENERATING_ASSETS",
        "message": "Asset generation triggered successfully."
    }

@router.get("/content/{job_id}/assets")
async def get_assets(job_id: str) -> Dict[str, Any]:
    repo = AssetRepository()
    assets = repo.get_assets_by_job(job_id)
    return {"success": True, "job_id": job_id, "assets": [a.dict() for a in assets]}

@router.post("/content/{job_id}/assets/approve")
async def approve_assets(job_id: str) -> Dict[str, Any]:
    return {"success": True, "message": "Assets approved for final rendering."}

from src.workflow.render import RenderRepository, MockVideoRenderer, MockYouTubePublisher
from src.workflow.telegram import TelegramNotifier

async def run_render_task(job_id: str, content_repo: ContentRepository, render_repo: RenderRepository):
    job = content_repo.get_job(job_id)
    if not job:
        return
        
    try:
        content_repo.update_job_status(job_id, ContentStatus.RENDERING, ContentStage.RENDERING_VIDEO)
        await manager.broadcast({
            "event": "RENDER_STARTED",
            "data": {"job_id": job_id, "status": "RENDERING"}
        })
        
        notifier = TelegramNotifier()
        await notifier.send_message(f"🎬 <b>Render Started</b>\nJob: {job.topic}")
        
        renderer = MockVideoRenderer()
        
        async def progress_cb(progress: int):
            await manager.broadcast({
                "event": "RENDER_PROGRESS",
                "data": {"job_id": job_id, "progress": progress}
            })
            
        render_result = await renderer.render_video(job_id, progress_cb)
        render_repo.save_render(render_result)
        
        content_repo.update_job_status(job_id, ContentStatus.VIDEO_READY, ContentStage.VIDEO_RENDERED)
        
        await manager.broadcast({
            "event": "RENDER_COMPLETED",
            "data": {"job_id": job_id, "status": "VIDEO_READY", "output_path": render_result.output_path}
        })
        await notifier.send_message(f"✅ <b>Render Completed</b>\nJob: {job.topic}\nTime: {render_result.render_time:.1f}s")
        
    except Exception as e:
        content_repo.update_job_status(job_id, ContentStatus.RENDER_FAILED, ContentStage.RENDERING_VIDEO)
        await manager.broadcast({
            "event": "RENDER_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "RENDER_FAILED"}
        })
        notifier = TelegramNotifier()
        await notifier.send_message(f"❌ <b>Render Failed</b>\nJob: {job.topic}\nError: {str(e)}")

@router.post("/content/{job_id}/render")
async def trigger_render(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    render_repo = RenderRepository()
    
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.ASSETS_READY, ContentStatus.RENDER_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be ASSETS_READY. Current state: {job.status}")
        
    background_tasks.add_task(run_render_task, job_id, content_repo, render_repo)
    return {"success": True, "job_id": job_id, "status": "RENDERING"}

@router.get("/content/{job_id}/render")
async def get_render(job_id: str) -> Dict[str, Any]:
    repo = RenderRepository()
    render = repo.get_render_by_job(job_id)
    if not render:
        raise HTTPException(status_code=404, detail="No render found for this job")
    return {"success": True, "job_id": job_id, "render": render.dict()}

async def run_publish_task(job_id: str, visibility: str, content_repo: ContentRepository, render_repo: RenderRepository):
    job = content_repo.get_job(job_id)
    render = render_repo.get_render_by_job(job_id)
    if not job or not render:
        return
        
    try:
        content_repo.update_job_status(job_id, ContentStatus.PUBLISHING, ContentStage.PUBLISHING_VIDEO)
        await manager.broadcast({
            "event": "UPLOAD_STARTED",
            "data": {"job_id": job_id, "status": "PUBLISHING"}
        })
        
        publisher = MockYouTubePublisher()
        pub_result = await publisher.publish(job_id, visibility)
        
        # Update render metadata
        render.youtube_video_id = pub_result["youtube_video_id"]
        render.youtube_url = pub_result["youtube_url"]
        render.visibility = pub_result["visibility"]
        render.upload_time = pub_result["upload_time"]
        render.published_at = pub_result["published_at"]
        render.status = "PUBLISHED"
        render_repo.save_render(render)
        
        content_repo.update_job_status(job_id, ContentStatus.PUBLISHED, ContentStage.VIDEO_PUBLISHED)
        
        await manager.broadcast({
            "event": "UPLOAD_COMPLETED",
            "data": {"job_id": job_id, "status": "PUBLISHED", "url": render.youtube_url}
        })
        
        notifier = TelegramNotifier()
        await notifier.send_message(f"🚀 <b>Video Published</b>\nJob: {job.topic}\nURL: {render.youtube_url}")
        
    except Exception as e:
        content_repo.update_job_status(job_id, ContentStatus.PUBLISH_FAILED, ContentStage.PUBLISHING_VIDEO)
        await manager.broadcast({
            "event": "UPLOAD_FAILED",
            "data": {"job_id": job_id, "error": str(e), "status": "PUBLISH_FAILED"}
        })

class PublishRequest(BaseModel):
    visibility: str = "Unlisted"

@router.post("/content/{job_id}/publish")
async def trigger_publish(job_id: str, request: PublishRequest, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    render_repo = RenderRepository()
    
    job = content_repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    if job.status not in (ContentStatus.VIDEO_READY, ContentStatus.PUBLISH_FAILED):
        raise HTTPException(status_code=400, detail=f"Job must be VIDEO_READY. Current state: {job.status}")
        
    background_tasks.add_task(run_publish_task, job_id, request.visibility, content_repo, render_repo)
    return {"success": True, "job_id": job_id, "status": "PUBLISHING"}

from src.workflow.analytics import AnalyticsRepository, MockYouTubeAnalytics
from src.workflow.learning_paths import LearningPathRepository
from src.ai.client import GeminiClient

async def run_analytics_sync_task(job_id: str, video_id: str, content_repo: ContentRepository, analytics_repo: AnalyticsRepository):
    try:
        mock_api = MockYouTubeAnalytics()
        analytics_data = await mock_api.fetch_analytics(job_id, video_id)
        
        # Save raw data first
        analytics_repo.save_analytics(analytics_data)
        
        # Get AI Insights
        job = content_repo.get_job(job_id)
        if job and job.script:
            client = GeminiClient()
            insights = await client.generate_insights(job.script, analytics_data.model_dump())
            analytics_data.ai_insights = insights
            analytics_repo.save_analytics(analytics_data)
        
        await manager.broadcast({
            "event": "ANALYTICS_SYNC_COMPLETED",
            "data": {"job_id": job_id}
        })
    except Exception as e:
        print(f"Failed to sync analytics: {e}")

@router.post("/content/{job_id}/analytics/sync")
async def sync_analytics(job_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    content_repo = ContentRepository()
    render_repo = RenderRepository()
    analytics_repo = AnalyticsRepository()
    
    job = content_repo.get_job(job_id)
    render = render_repo.get_render_by_job(job_id)
    if not job or not render or not render.youtube_video_id:
        raise HTTPException(status_code=400, detail="Cannot sync analytics for unpublished video")
        
    background_tasks.add_task(run_analytics_sync_task, job_id, render.youtube_video_id, content_repo, analytics_repo)
    return {"success": True, "message": "Analytics sync started"}

@router.get("/content/{job_id}/analytics")
async def get_analytics(job_id: str) -> Dict[str, Any]:
    analytics_repo = AnalyticsRepository()
    data = analytics_repo.get_latest_analytics(job_id)
    if not data:
        raise HTTPException(status_code=404, detail="No analytics found")
    return {"success": True, "analytics": data.model_dump()}

@router.get("/library")
async def get_library() -> Dict[str, Any]:
    content_repo = ContentRepository()
    jobs = content_repo.get_all_jobs()
    return {"success": True, "items": [j.model_dump() for j in jobs]}

@router.get("/library/search")
async def search_library(q: str = "") -> Dict[str, Any]:
    content_repo = ContentRepository()
    jobs = content_repo.get_all_jobs()
    q = q.lower()
    results = [j.model_dump() for j in jobs if q in j.topic.lower() or (j.script and q in j.script.lower())]
    return {"success": True, "items": results}

class LearningPathCreateReq(BaseModel):
    title: str
    description: str

@router.post("/learning-paths")
async def create_learning_path(request: LearningPathCreateReq) -> Dict[str, Any]:
    repo = LearningPathRepository()
    path = repo.create_path(request.title, request.description)
    return {"success": True, "path": path.model_dump()}

@router.get("/learning-paths")
async def get_learning_paths() -> Dict[str, Any]:
    repo = LearningPathRepository()
    paths = repo.get_all_paths()
    return {"success": True, "paths": [p.model_dump() for p in paths]}

class LearningPathNodeCreateReq(BaseModel):
    job_id: str
    order_index: int

@router.post("/learning-paths/{path_id}/nodes")
async def add_node_to_path(path_id: str, request: LearningPathNodeCreateReq) -> Dict[str, Any]:
    repo = LearningPathRepository()
    node = repo.add_node_to_path(path_id, request.job_id, request.order_index)
    return {"success": True, "node": node.model_dump()}

@router.post("/content", status_code=status.HTTP_201_CREATED)
async def create_content_job(request: ContentJobCreate) -> Dict[str, Any]:
    repo = ContentRepository()
    try:
        job = repo.create_job(request)
        return {
            "success": True,
            "job_id": job.id,
            "status": job.status.value,
            "current_stage": job.current_stage.value,
            "message": "Content job created successfully."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal Server Error")

@router.get("/content", response_model=List[ContentJob])
async def get_all_content_jobs():
    repo = ContentRepository()
    return repo.get_all_jobs()

@router.get("/content/{job_id}", response_model=ContentJob)
async def get_content_job(job_id: str):
    repo = ContentRepository()
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
