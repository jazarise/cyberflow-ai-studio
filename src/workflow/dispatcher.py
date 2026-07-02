import logging
import uuid
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Callable
from .models import Event, EventType, WorkflowState, Job
from .events import event_bus
from .state_machine import StateMachine
from .jobs import JobRepository
from . import workers

logger = logging.getLogger(__name__)

class Dispatcher:
    def __init__(self, job_repo: JobRepository):
        self.repo = job_repo
        self.executor = ThreadPoolExecutor(max_workers=10, thread_name_prefix="DispatcherWorker")
        self._register_handlers()

    def _register_handlers(self):
        # Trigger
        event_bus.subscribe(EventType.MANUAL_GENERATE_REQUESTED, self.handle_manual_generate)
        event_bus.subscribe(EventType.JOB_CREATED, self.handle_job_created)
        
        # Pipeline steps
        event_bus.subscribe(EventType.SCRIPT_GENERATED, self.handle_script_generated)
        event_bus.subscribe(EventType.QA_COMPLETED, self.handle_qa_completed)
        event_bus.subscribe(EventType.ALL_LANGUAGES_READY, self.handle_all_languages_ready)
        event_bus.subscribe(EventType.AUTO_REGENERATE_REQUESTED, self.handle_auto_regenerate)
        event_bus.subscribe(EventType.VISUAL_PLAN_READY, self.handle_visual_plan_ready)
        event_bus.subscribe(EventType.VOICE_READY, self.handle_voice_ready)
        event_bus.subscribe(EventType.THUMBNAILS_READY, self.handle_thumbnails_ready)
        event_bus.subscribe(EventType.VIDEO_RENDERED, self.handle_video_rendered)
        event_bus.subscribe(EventType.SUBTITLES_READY, self.handle_subtitles_ready)
        
        # Review
        event_bus.subscribe(EventType.TELEGRAM_REVIEW_SENT, self.handle_telegram_sent)
        event_bus.subscribe(EventType.REVIEW_APPROVED, self.handle_review_approved)
        
        # A/B Testing
        event_bus.subscribe(EventType.EXPERIMENT_CREATED, self.handle_experiment_created)
        event_bus.subscribe(EventType.VARIANTS_READY, self.handle_variants_ready)
        event_bus.subscribe(EventType.EXPERIMENT_STARTED, self.handle_experiment_started)
        event_bus.subscribe(EventType.EXPERIMENT_COMPLETED, self.handle_experiment_completed)
        event_bus.subscribe(EventType.WINNER_SELECTED, self.handle_winner_selected)
        event_bus.subscribe(EventType.EXPERIMENT_FAILED, self.handle_experiment_failed)
        
        # Research
        event_bus.subscribe(EventType.RESEARCH_STARTED, self.handle_research_started)
        event_bus.subscribe(EventType.SOURCES_COLLECTED, self.handle_sources_collected)
        event_bus.subscribe(EventType.ANALYSIS_COMPLETE, self.handle_analysis_complete)
        event_bus.subscribe(EventType.TOPICS_CLUSTERED, self.handle_topics_clustered)
        event_bus.subscribe(EventType.RESEARCH_REPORT_READY, self.handle_research_report_ready)
        event_bus.subscribe(EventType.TOPIC_APPROVED, self.handle_topic_approved)
        event_bus.subscribe(EventType.RESEARCH_FAILED, self.handle_research_failed)
        event_bus.subscribe(EventType.SOURCE_FAILED, self.handle_source_failed)
        
        # Publishing
        event_bus.subscribe(EventType.PUBLISH_SUCCEEDED, self.handle_publish_succeeded)
        
        # Post-Publish
        event_bus.subscribe(EventType.ANALYTICS_COMPLETE, self.handle_analytics_complete)
        event_bus.subscribe(EventType.LEARNING_COMPLETE, self.handle_learning_complete)
        
        # Errors
        event_bus.subscribe(EventType.JOB_FAILED, self.handle_job_failed)
        event_bus.subscribe(EventType.LOCALIZATION_FAILED, self.handle_localization_failed)
        event_bus.subscribe(EventType.VOICE_GENERATION_FAILED, self.handle_voice_failed)
        event_bus.subscribe(EventType.THUMBNAIL_GENERATION_FAILED, self.handle_thumbnail_failed)
        event_bus.subscribe(EventType.ANALYTICS_FAILED, self.handle_analytics_failed)
        event_bus.subscribe(EventType.LEARNING_FAILED, self.handle_learning_failed)

    def _transition_state(self, job_id: str, new_state: WorkflowState):
        job = self.repo.get_job(job_id)
        if not job:
            logger.error(f"Cannot transition unknown job {job_id}")
            return
            
        StateMachine.validate_transition(job.state, new_state)
        self.repo.update_job_state(job_id, new_state)
        logger.info(f"Job {job_id} transitioned from {job.state.value} to {new_state.value}")

    def _dispatch_worker(self, worker_func: Callable[[str], None], job_id: str):
        def wrapper():
            try:
                worker_func(job_id)
            except Exception as e:
                logger.error(f"Worker {worker_func.__name__} failed for job {job_id}: {e}", exc_info=True)
                event_bus.emit(Event(event_type=EventType.JOB_FAILED, job_id=job_id, payload={"error": str(e)}))
                
        # Run the worker in the thread pool to unblock the EventBus and limit concurrency
        self.executor.submit(wrapper)

    def handle_manual_generate(self, event: Event):
        job_id = str(uuid.uuid4())
        lesson_id = event.payload.get("lesson_id", "manual_lesson")
        job = Job(job_id=job_id, lesson_id=lesson_id)
        self.repo.create_job(job)
        
        self._transition_state(job_id, WorkflowState.LESSON_SELECTED)
        event_bus.emit(Event(event_type=EventType.JOB_CREATED, job_id=job_id, payload={"lesson_id": lesson_id}))

    def handle_job_created(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.GENERATING_CONTENT)
        self._dispatch_worker(workers.start_ai_worker, event.job_id)

    def handle_script_generated(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.CONTENT_GENERATED)
        self._transition_state(event.job_id, WorkflowState.QUALITY_ASSURANCE)
        self._dispatch_worker(workers.start_qa_worker, event.job_id)
        
    def handle_qa_completed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.VISUAL_PLANNING)
        self._dispatch_worker(workers.start_visual_planner_worker, event.job_id)

    def handle_all_languages_ready(self, event: Event):
        # Parent job has completed localization successfully
        self._transition_state(event.job_id, WorkflowState.COMPLETED)
        
        # Create child jobs for each language
        localized_scripts = event.payload.get("localized_scripts", {})
        
        for lang, script in localized_scripts.items():
            child_job_id = str(uuid.uuid4())
            child_job = Job(
                job_id=child_job_id,
                lesson_id=event.lesson_id or "unknown",
                parent_job_id=event.job_id,
                language=lang,
                state=WorkflowState.VISUAL_PLANNING
            )
            # Carry over data
            parent_job = self.repo.get_job(event.job_id)
            if parent_job:
                child_job.data = parent_job.data.copy()
            child_job.data["script"] = script
            child_job.data["language"] = lang
            
            self.repo.create_job(child_job)
            logger.info(f"Created localized child job {child_job_id} for language {lang}")
            
            self._dispatch_worker(workers.start_visual_planner_worker, child_job_id)

    def handle_auto_regenerate(self, event: Event):
        # QA failed, retry generation
        self._transition_state(event.job_id, WorkflowState.GENERATING_CONTENT)
        self._dispatch_worker(workers.start_ai_worker, event.job_id)
        
    def handle_visual_plan_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.RENDERING)
        self._dispatch_worker(workers.start_renderer_worker, event.job_id)

    def handle_voice_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.THUMBNAILS_GENERATING)
        self._dispatch_worker(workers.start_thumbnail_worker, event.job_id)

    def handle_thumbnails_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.RENDERING)
        self._dispatch_worker(workers.start_renderer_worker, event.job_id)

    def handle_video_rendered(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.RENDERED)
        self._transition_state(event.job_id, WorkflowState.WAITING_REVIEW)
        # UI Dashboard will pick it up from here, no need for telegram worker
        
    def handle_subtitles_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.WAITING_REVIEW)
        self._dispatch_worker(workers.start_telegram_worker, event.job_id)

    def handle_telegram_sent(self, event: Event):
        logger.info(f"Telegram review sent for job {event.job_id}, waiting for human approval.")

    def handle_review_approved(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.APPROVED)
        self._transition_state(event.job_id, WorkflowState.PUBLISHING)
        self._dispatch_worker(workers.start_publishing_worker, event.job_id)

    def handle_experiment_created(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.VARIANTS_GENERATING)
        self._dispatch_worker(workers.start_variant_generator, event.job_id)

    def handle_variants_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.EXPERIMENT_SCHEDULING)
        self._dispatch_worker(workers.start_experiment_scheduler, event.job_id)

    def handle_experiment_started(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.EXPERIMENT_RUNNING)
        logger.info(f"Experiment started for job {event.job_id}. Waiting for completion.")

    def handle_experiment_completed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.EXPERIMENT_ANALYZING)
        self._dispatch_worker(workers.start_experiment_analyzer, event.job_id)

    def handle_winner_selected(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.PUBLISHING)
        self._dispatch_worker(workers.start_publishing_worker, event.job_id)

    def handle_experiment_failed(self, event: Event):
        logger.warning(f"Experiment failed or unsupported for {event.job_id}. Falling back to standard publishing.")
        self._transition_state(event.job_id, WorkflowState.PUBLISHING)
        self._dispatch_worker(workers.start_publishing_worker, event.job_id)

    # Research Event Handlers
    
    def handle_research_started(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.RESEARCHING)
        self._dispatch_worker(workers.start_research_collection, event.job_id)
        
    def handle_sources_collected(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.ANALYZING_TRENDS)
        self._dispatch_worker(workers.start_trend_analysis, event.job_id)
        
    def handle_analysis_complete(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.CLUSTERING_TOPICS)
        self._dispatch_worker(workers.start_topic_clustering, event.job_id)
        
    def handle_topics_clustered(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.SCORING_OPPORTUNITIES)
        self._dispatch_worker(workers.start_opportunity_scoring, event.job_id)
        
    def handle_research_report_ready(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.EDITORIAL_REVIEW)
        logger.info(f"Research Report ready for job {event.job_id}. Awaiting Editorial Review.")
        
    def handle_topic_approved(self, event: Event):
        # A topic was approved! We create a brand new CONTENT job and start the curriculum/generation pipeline.
        new_job_id = str(uuid.uuid4())
        lesson_id = event.payload.get("lesson_id", "dynamic_lesson")
        
        # Could import JobType here to be explicit
        new_job = Job(job_id=new_job_id, lesson_id=lesson_id)
        # Seed with topic data
        new_job.data["research_topic"] = event.payload.get("topic")
        new_job.data["difficulty"] = event.payload.get("difficulty", "Beginner")
        
        self.repo.create_job(new_job)
        self._transition_state(new_job_id, WorkflowState.LESSON_SELECTED)
        
        logger.info(f"Topic approved! Started new Content Job {new_job_id}")
        event_bus.emit(Event(event_type=EventType.JOB_CREATED, job_id=new_job_id, payload={"lesson_id": lesson_id}))

    def handle_research_failed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.FAILED)
        logger.error(f"Research failed for job {event.job_id}. Job failed.")
        
    def handle_source_failed(self, event: Event):
        logger.warning(f"A research source failed for job {event.job_id}, but research continues.")

    # Other Handlers

    def handle_publish_succeeded(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.PUBLISHED)
        self._transition_state(event.job_id, WorkflowState.ANALYTICS)
        event_bus.emit(Event(event_type=EventType.ANALYTICS_COLLECTION_STARTED, job_id=event.job_id))
        self._dispatch_worker(workers.start_analytics_worker, event.job_id)
        
    def handle_analytics_complete(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.LEARNING)
        event_bus.emit(Event(event_type=EventType.LEARNING_STARTED, job_id=event.job_id))
        self._dispatch_worker(workers.start_learning_worker, event.job_id)
        
    def handle_learning_complete(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.COMPLETED)
        event_bus.emit(Event(event_type=EventType.WORKFLOW_COMPLETED, job_id=event.job_id))

    def handle_job_failed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.FAILED)
        logger.error(f"Job {event.job_id} failed permanently. Moved to FAILED state.")

    def handle_voice_failed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.FAILED)
        logger.error(f"Voice generation failed for job {event.job_id}. Job failed.")

    def handle_thumbnail_failed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.FAILED)
        logger.error(f"Thumbnail generation failed for job {event.job_id}. Job failed.")

    def handle_localization_failed(self, event: Event):
        self._transition_state(event.job_id, WorkflowState.FAILED)
        logger.error(f"Localization failed for job {event.job_id}. Job failed.")

    def handle_analytics_failed(self, event: Event):
        logger.error(f"Analytics collection failed for job {event.job_id}. Job stays PUBLISHED but analytics failed.")
        
    def handle_learning_failed(self, event: Event):
        logger.error(f"Learning engine failed for job {event.job_id}. Job stays ANALYTICS but learning failed.")
