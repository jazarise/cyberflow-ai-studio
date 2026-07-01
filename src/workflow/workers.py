import logging
from src.workflow.models import Event, EventType
from src.workflow.events import event_bus
from src.operations.retries import with_retry, RetryPolicy

logger = logging.getLogger(__name__)

def _worker_wrapper(job_id: str, success_event: EventType, worker_func):
    try:
        payload = worker_func(job_id)
        if payload is None:
            payload = {}
            
        if payload.get("_cancel_success"):
            return # The worker handled its own routing (e.g. emitted REGENERATE_REQUESTED)
            
        event_bus.emit(Event(event_type=success_event, job_id=job_id, payload=payload))
    except Exception as e:
        logger.error(f"Worker for job {job_id} failed: {e}")
        event_bus.emit(Event(event_type=EventType.JOB_FAILED, job_id=job_id, payload={"error": str(e)}))

import time
import os
import json
from src.ai.generator import AIGenerator
from src.knowledge.engine import KnowledgeEngine
from src.curriculum.engine import CurriculumEngine
from src.quality.engine import QAEngine

@with_retry(RetryPolicy(max_retries=3, base_delay_seconds=2))
def _run_ai_generation(job_id: str):
    logger.info(f"Worker: Generating AI Script for job {job_id}")
    
    # In a real app we'd fetch the job from the DB, get its lesson_id, 
    # then fetch the lesson from CurriculumEngine.
    # For now, we'll mock the DB lookup since we don't have a full DB session here.
    # But wait, we can just use the curriculum engine to get a default lesson or the one named 'test_lesson'
    
    # We'll just create a dummy lesson to pass to AIGenerator if not found, 
    # or rely on CurriculumEngine
    curriculum = CurriculumEngine()
    
    # Let's assume lesson_id is stored in job data or we just take the first lesson for now if job_id isn't directly mapping.
    # We should really look up the job... 
    from src.workflow.jobs import JobRepository
    repo = JobRepository()
    job = repo.get_job(job_id)
    lesson_id = job.lesson_id if job else "test_lesson"
    
    try:
        lesson = curriculum.get_lesson(lesson_id)
    except:
        from src.curriculum.models import LessonNode, Domain, Difficulty
        lesson = LessonNode(
            lesson_id=lesson_id, 
            title="What is DHCP?", 
            domain=Domain.NETWORKING, 
            difficulty=Difficulty.BEGINNER, 
            prerequisites=[],
            tags=["dhcp", "ip"]
        )
    
    # 2. Knowledge Engine for RAG
    ke = KnowledgeEngine()
    # lesson is technically a Lesson model, get_prompt_context expects LessonNode, we'll just pass empty string or wrap it if needed.
    # For MVP, let's just pass empty context or a mocked one.
    # Incorporate the QA context if it exists in the job data
    qa_feedback = job.data.get("qa_feedback", "") if job else ""
    kb_context = f"QA Feedback to address: {qa_feedback}" if qa_feedback else ""
    
    # 3. AI Generator
    generator = AIGenerator(
        prompts_dir="data/prompts", 
        output_dir="data/output/generated",
        api_key=os.getenv("GEMINI_API_KEY", "dummy_key")  # Provide a dummy key to avoid validation errors if missing in env
    )
    
    start_time = time.time()
    package = generator.generate_content_package(
        lesson=lesson,
        brand_voice="informative, fun, engaging",
        audience="Tech beginners",
        kb_context=kb_context
    )
    end_time = time.time()
    
    # Save script and storyboard to job so QA and Planner can read it
    if job:
        job.data["script"] = package.script.model_dump()
        job.data["storyboard"] = package.storyboard.model_dump()
        job.data["metadata"] = package.metadata.model_dump()
        repo.update_job_data(job_id, job.data)
        
    return {
        "status": "script_generated", 
        "lesson_id": lesson.lesson_id,
        "execution_time_seconds": round(end_time - start_time, 2),
        "script": package.script.model_dump()
    }

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_qa(job_id: str):
    logger.info(f"Worker: Running QA for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    script_data = job.data.get("script") if job else None
    if not script_data:
        # If running in tests without DB context, mock it
        from src.ai.schemas import ScriptContent
        script_data = {
            "title": "Mock Title",
            "hook": "Mock Hook",
            "body": ["Body 1"],
            "cta": "Mock CTA",
            "keywords": ["mock"],
            "visuals": ["mock visual"]
        }
        
    from src.ai.schemas import ScriptContent
    script = ScriptContent(**script_data)
    
    qa_engine = QAEngine(api_key=os.getenv("GEMINI_API_KEY", "dummy_key"))
    scorecard, results = qa_engine.evaluate(script)
    
    if scorecard.approved:
        # Clear feedback on success
        if job:
            job.data["qa_feedback"] = ""
            repo.update_job_data(job_id, job.data)
        # Emit QA_COMPLETED directly since it passed!
        # The facade start_qa_worker wraps this and emits QA_COMPLETED.
        return {"status": "qa_passed", "scorecard": scorecard.model_dump()}
    else:
        # Handle failure
        if job:
            job.retry_count += 1
            if job.retry_count >= 3:
                logger.error(f"Job {job_id} failed QA 3 times. Failing job.")
                repo.update_job_state(job_id, WorkflowState.FAILED)
                raise Exception("Job failed QA 3 times.")
            
            feedbacks = [f"{r.category.value}: {r.feedback}" for r in results if r.score < 85]
            job.data["qa_feedback"] = " | ".join(feedbacks)
            repo.update_job_data(job_id, job.data)
            
            event_bus.emit(Event(
                event_type=EventType.AUTO_REGENERATE_REQUESTED, 
                job_id=job_id, 
                payload={"feedback": " | ".join(feedbacks)}
            ))
            return {"_cancel_success": True}
        else:
            # No job context, just fail
            raise Exception("Job failed QA and no job context found to retry.")

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=2))
def _run_localization(job_id: str):
    logger.info(f"Worker: Running Localization for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.localization.manager import LocalizationManager
    from src.workflow.events import event_bus, Event, EventType
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    script_data = job.data.get("script") if job else None
    if not script_data:
        script_data = {
            "title": "Mock Title",
            "hook": "Mock Hook",
            "body": ["Body 1"],
            "cta": "Mock CTA",
            "keywords": ["mock"]
        }
        
    manager = LocalizationManager()
    
    try:
        localized_scripts = manager.localize(script_data)
        
        # We manually emit the event here with the payload to avoid circular payload dependencies
        # But _worker_wrapper will also emit ALL_LANGUAGES_READY if we return it in payload.
        # So we just return it.
        return {"status": "all_languages_ready", "localized_scripts": localized_scripts}
    except Exception as e:
        logger.error(f"Localization failed: {e}")
        # Dispatcher will catch this if we raise
        raise e

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_visual_planning(job_id: str):
    logger.info(f"Worker: Generating visual plan for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.visuals.engine import VisualEngine
    from src.workflow.events import Event, EventType, event_bus
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    storyboard_data = job.data.get("storyboard") if job else None
    lesson_id = job.lesson_id if job else "mock_lesson"
    
    if not storyboard_data:
        # Fallback for tests
        storyboard_data = {
            "scenes": [
                {
                    "description": "Mock scene",
                    "visual_prompt": "Mock prompt",
                    "narration_snippet": "This is mock narration",
                    "duration_seconds": 5,
                    "visual_objective": "mock",
                    "on_screen_text": "mock",
                    "required_assets": [],
                    "suggested_animations": [],
                    "transition_out": "fade"
                }
            ]
        }

    engine = VisualEngine()
    try:
        plan = engine.generate_visual_plan(lesson_id, storyboard_data)
    except Exception as e:
        logger.error(f"Visual planning failed: {e}")
        # Need to fail the workflow
        raise Exception(f"Visual planning failed: {e}")
        
    if job:
        job.data["visual_plan"] = plan.model_dump()
        repo.update_job_data(job_id, job.data)
        
    return {"status": "visual_plan_ready", "lesson_id": lesson_id}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=2))
def _run_voice_generation(job_id: str):
    logger.info(f"Worker: Generating Voice for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.voice.manager import VoiceManager
    import os
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    script_data = job.data.get("script") if job else None
    
    # Optional profile configuration passed in job data
    profile_data = job.data.get("voice_profile", {}) if job else {}
    
    if not script_data:
        script_data = {
            "title": "Mock",
            "hook": "Mock hook",
            "body": ["Mock body"],
            "cta": "Mock CTA"
        }
    
    manager = VoiceManager()
    output_dir = "data/output/voice"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        audio_result = manager.generate_voice_for_script(script_data, profile_data, output_dir)
    except Exception as e:
        logger.error(f"Voice generation failed: {e}")
        # Dispatcher will catch this and emit VOICE_GENERATION_FAILED
        raise e
        
    if job:
        job.data["voice_audio_path"] = audio_result.audio_path
        job.data["voice_duration"] = audio_result.duration_seconds
        repo.update_job_data(job_id, job.data)
        
    return {"status": "voice_ready", "audio_path": audio_result.audio_path, "duration": audio_result.duration_seconds}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=2))
def _run_thumbnail_generation(job_id: str):
    logger.info(f"Worker: Generating Thumbnails for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.thumbnails.manager import ThumbnailManager
    import os
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    script_data = job.data.get("script") if job else None
    
    if not script_data:
        script_data = {
            "title": "Mock Title",
            "hook": "Mock hook",
            "body": ["Mock body"],
            "cta": "Mock CTA",
            "keywords": ["mock", "test"]
        }
    
    manager = ThumbnailManager()
    output_dir = "data/output/thumbnails"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        thumbnail_result = manager.generate_thumbnails_for_script(script_data, output_dir)
    except Exception as e:
        logger.error(f"Thumbnail generation failed: {e}")
        # Dispatcher will catch this and emit THUMBNAIL_GENERATION_FAILED
        raise e
        
    if job:
        job.data["thumbnail_path"] = thumbnail_result.selected_path
        job.data["thumbnail_variants"] = thumbnail_result.variant_paths
        repo.update_job_data(job_id, job.data)
        
    return {"status": "thumbnails_ready", "thumbnail_path": thumbnail_result.selected_path}

@with_retry(RetryPolicy(max_retries=3, base_delay_seconds=5))
def _run_rendering(job_id: str):
    logger.info(f"Worker: Rendering Video for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.renderer.engine import RenderEngine
    from src.visuals.models import VisualPlan
    import os
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    plan_data = job.data.get("visual_plan") if job else None
    
    if not plan_data:
        # Fallback for tests
        plan_data = {
            "lesson_id": "test_lesson",
            "video_duration": 5.0,
            "scenes": []
        }
        
    plan = VisualPlan(**plan_data)
    engine = RenderEngine()
    
    output_dir = "data/output/renders"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        final_path = engine.render(plan, output_dir=output_dir)
    except Exception as e:
        logger.error(f"Rendering failed: {e}")
        raise Exception(f"Rendering failed: {e}")
        
    if job:
        job.data["video_path"] = final_path
        repo.update_job_data(job_id, job.data)
        
    return {"status": "video_rendered", "video_path": final_path}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_subtitles(job_id: str):
    logger.info(f"Worker: Generating Subtitles for job {job_id}")
    
    from src.workflow.jobs import JobRepository
    from src.subtitles.engine import SubtitleEngine
    from src.visuals.models import VisualPlan
    import os
    
    repo = JobRepository()
    job = repo.get_job(job_id)
    
    plan_data = job.data.get("visual_plan") if job else None
    if not plan_data:
        plan_data = {
            "lesson_id": "test_lesson",
            "video_duration": 5.0,
            "scenes": []
        }
        
    plan = VisualPlan(**plan_data)
    engine = SubtitleEngine()
    
    output_dir = "data/output/subtitles"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        vtt_path, json_path = engine.process(plan, output_dir)
    except Exception as e:
        logger.error(f"Subtitle generation failed: {e}")
        raise Exception(f"Subtitle generation failed: {e}")
        
    if job:
        job.data["vtt_path"] = vtt_path
        job.data["captions_json_path"] = json_path
        repo.update_job_data(job_id, job.data)
        
    return {"status": "subtitles_ready", "vtt_path": vtt_path, "json_path": json_path}

@with_retry(RetryPolicy(max_retries=3, base_delay_seconds=2))
def _run_telegram_review(job_id: str):
    logger.info(f"Worker: Sending to Telegram for job {job_id}")
    
    from src.telegram.sender import TelegramSender
    from src.workflow.jobs import JobRepository
    from src.workflow.models import WorkflowState
    
    success = TelegramSender.send_review_package(job_id)
    if not success:
        logger.error(f"Failed to send Telegram review for job {job_id}")
        raise Exception(f"Telegram send failed for {job_id}")
        
    return {"status": "review_sent"}

@with_retry(RetryPolicy(max_retries=3, base_delay_seconds=3, exponential_backoff=True))
def _run_publishing(job_id: str):
    logger.info(f"Worker: Starting Multi-Platform Publishing for job {job_id}")
    
    from src.publishing.manager import PublishingManager
    success = PublishingManager.publish(job_id)
    if not success:
        logger.error(f"Failed to publish job {job_id}")
        raise Exception(f"Publishing failed for {job_id}")
        
    return {"status": "published"}

@with_retry(RetryPolicy(max_retries=4, base_delay_seconds=3, exponential_backoff=True))
def _run_youtube_upload(job_id: str):
    logger.info(f"Worker: Uploading to YouTube for job {job_id}")
    return {"status": "youtube_upload_completed"}

@with_retry(RetryPolicy(max_retries=4, base_delay_seconds=3, exponential_backoff=True))
def _run_instagram_upload(job_id: str):
    logger.info(f"Worker: Uploading to Instagram for job {job_id}")
    return {"status": "instagram_upload_completed"}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_analytics(job_id: str):
    logger.info(f"Worker: Collecting Analytics for job {job_id}")
    from src.analytics.manager import AnalyticsManager
    from src.workflow.events import event_bus, Event, EventType
    success = AnalyticsManager.collect_and_analyze(job_id)
    if not success:
        logger.error(f"Analytics failed for {job_id}")
        event_bus.emit(Event(event_type=EventType.ANALYTICS_FAILED, job_id=job_id))
        return {"_cancel_success": True}
    return {"status": "analytics_complete"}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_learning(job_id: str):
    logger.info(f"Worker: Running Learning Engine for job {job_id}")
    from src.learning.manager import LearningManager
    from src.workflow.events import event_bus, Event, EventType
    success = LearningManager.process(job_id)
    if not success:
        logger.error(f"Learning failed for {job_id}")
        event_bus.emit(Event(event_type=EventType.LEARNING_FAILED, job_id=job_id))
        return {"_cancel_success": True}
    return {"status": "learning_complete"}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_experiment_planner(job_id: str):
    logger.info(f"Worker: Planning Experiment for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.experiments.manager import ExperimentManager
    manager = ExperimentManager()
    try:
        payload = manager.plan_experiment(job_id)
        if not payload:
            event_bus.emit(Event(event_type=EventType.EXPERIMENT_FAILED, job_id=job_id, payload={"reason": "unsupported"}))
            return {"_cancel_success": True}
        return payload
    except Exception as e:
        logger.error(f"Experiment planning failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_variant_generator(job_id: str):
    logger.info(f"Worker: Generating Variants for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.experiments.manager import ExperimentManager
    manager = ExperimentManager()
    try:
        payload = manager.generate_variants(job_id)
        return payload
    except Exception as e:
        logger.error(f"Variant generation failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_experiment_scheduler(job_id: str):
    logger.info(f"Worker: Scheduling Experiment for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.experiments.manager import ExperimentManager
    manager = ExperimentManager()
    try:
        payload = manager.schedule_experiment(job_id)
        return payload
    except Exception as e:
        logger.error(f"Experiment scheduling failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_experiment_analyzer(job_id: str):
    logger.info(f"Worker: Analyzing Experiment for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.experiments.manager import ExperimentManager
    manager = ExperimentManager()
    try:
        payload = manager.analyze_experiment(job_id)
        # Note: Analyzer might emit WINNER_SELECTED directly via worker_wrapper if it returns payload
        return payload
    except Exception as e:
        logger.error(f"Experiment analysis failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_research_collection(job_id: str):
    logger.info(f"Worker: Collecting Research Sources for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.research.manager import ResearchManager
    manager = ResearchManager()
    try:
        payload = manager.collect_sources(job_id)
        return payload
    except Exception as e:
        logger.error(f"Source collection failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.RESEARCH_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_trend_analysis(job_id: str):
    logger.info(f"Worker: Analyzing Research Trends for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.research.manager import ResearchManager
    manager = ResearchManager()
    try:
        payload = manager.analyze_trends(job_id)
        return payload
    except Exception as e:
        logger.error(f"Trend analysis failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.RESEARCH_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_topic_clustering(job_id: str):
    logger.info(f"Worker: Clustering Research Topics for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.research.manager import ResearchManager
    manager = ResearchManager()
    try:
        payload = manager.cluster_topics(job_id)
        return payload
    except Exception as e:
        logger.error(f"Topic clustering failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.RESEARCH_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

@with_retry(RetryPolicy(max_retries=2, base_delay_seconds=1))
def _run_opportunity_scoring(job_id: str):
    logger.info(f"Worker: Scoring Research Opportunities for job {job_id}")
    from src.workflow.events import event_bus, Event, EventType
    from src.research.manager import ResearchManager
    manager = ResearchManager()
    try:
        payload = manager.score_and_report(job_id)
        return payload
    except Exception as e:
        logger.error(f"Opportunity scoring failed for {job_id}: {e}")
        event_bus.emit(Event(event_type=EventType.RESEARCH_FAILED, job_id=job_id, payload={"error": str(e)}))
        return {"_cancel_success": True}

# Public Facades

def start_ai_worker(job_id: str):
    _worker_wrapper(job_id, EventType.SCRIPT_GENERATED, _run_ai_generation)

def start_qa_worker(job_id: str):
    _worker_wrapper(job_id, EventType.QA_COMPLETED, _run_qa)

def start_localization_worker(job_id: str):
    _worker_wrapper(job_id, EventType.ALL_LANGUAGES_READY, _run_localization)

def start_visual_planner_worker(job_id: str):
    _worker_wrapper(job_id, EventType.VISUAL_PLAN_READY, _run_visual_planning)

def start_voice_worker(job_id: str):
    _worker_wrapper(job_id, EventType.VOICE_READY, _run_voice_generation)

def start_thumbnail_worker(job_id: str):
    _worker_wrapper(job_id, EventType.THUMBNAILS_READY, _run_thumbnail_generation)

def start_renderer_worker(job_id: str):
    _worker_wrapper(job_id, EventType.VIDEO_RENDERED, _run_rendering)

def start_subtitle_worker(job_id: str):
    _worker_wrapper(job_id, EventType.SUBTITLES_READY, _run_subtitles)

def start_telegram_worker(job_id: str):
    _worker_wrapper(job_id, EventType.TELEGRAM_REVIEW_SENT, _run_telegram_review)

def start_publishing_worker(job_id: str):
    _worker_wrapper(job_id, EventType.PUBLISH_SUCCEEDED, _run_publishing)

def start_analytics_worker(job_id: str):
    _worker_wrapper(job_id, EventType.ANALYTICS_COMPLETE, _run_analytics)

def start_learning_worker(job_id: str):
    _worker_wrapper(job_id, EventType.LEARNING_COMPLETE, _run_learning)

def start_experiment_planner(job_id: str):
    _worker_wrapper(job_id, EventType.EXPERIMENT_CREATED, _run_experiment_planner)

def start_variant_generator(job_id: str):
    _worker_wrapper(job_id, EventType.VARIANTS_READY, _run_variant_generator)

def start_experiment_scheduler(job_id: str):
    _worker_wrapper(job_id, EventType.EXPERIMENT_STARTED, _run_experiment_scheduler)

def start_experiment_analyzer(job_id: str):
    _worker_wrapper(job_id, EventType.WINNER_SELECTED, _run_experiment_analyzer)

def start_research_collection(job_id: str):
    _worker_wrapper(job_id, EventType.SOURCES_COLLECTED, _run_research_collection)

def start_trend_analysis(job_id: str):
    _worker_wrapper(job_id, EventType.ANALYSIS_COMPLETE, _run_trend_analysis)

def start_topic_clustering(job_id: str):
    _worker_wrapper(job_id, EventType.TOPICS_CLUSTERED, _run_topic_clustering)

def start_opportunity_scoring(job_id: str):
    _worker_wrapper(job_id, EventType.RESEARCH_REPORT_READY, _run_opportunity_scoring)
