import pytest
import os
import pytest
from unittest.mock import patch, MagicMock
from src.workflow.models import Event, EventType, WorkflowState
from src.workflow.events import event_bus
from src.workflow.dispatcher import Dispatcher
from src.workflow.jobs import JobRepository
from src.ai.schemas import ScriptContent
from src.quality.validators.core import ValidatorResponse

# A synchronous dispatcher for testing to avoid race conditions
class SyncDispatcher(Dispatcher):
    def _dispatch_worker(self, worker_func, job_id: str):
        # Run worker in the same thread
        worker_func(job_id)

@pytest.fixture
def mock_genai():
    with patch("src.ai.client.genai.Client") as MockClient:
        mock_instance = MagicMock()
        MockClient.return_value = mock_instance
        
        # We need to mock different responses depending on the schema!
        # But a simple way is just return a generic valid JSON that covers all schemas loosely,
        # OR we just side_effect it.
        # To avoid complex side effects, let's just make it return a valid object for whatever calls it.
        # In test_gemini_integration we mocked it carefully.
        # Let's do a simple side effect.
        responses = [
            # ScriptContent
            '''{"title": "T", "hook": "H", "body": ["B"], "cta": "C", "keywords": [], "visuals": []}''',
            # StoryboardContent
            '''{"scenes": [{"description": "S1", "visual_prompt": "P1", "narration_snippet": "N1", "duration_seconds": 5, "visual_objective": "O1", "on_screen_text": "T1", "required_assets": [], "suggested_animations": [], "transition_out": "fade"}]}''',
            # MetadataContent
            '''{"youtube_title": "Y", "youtube_description": "Y", "instagram_caption": "I", "hashtags": [], "cta": "C", "keywords": []}''',
            # ValidatorResponse (Technical)
            '''{"score": 95, "feedback": "Good"}''',
            # ValidatorResponse (Educational)
            '''{"score": 95, "feedback": "Good"}''',
            # ValidatorResponse (Engagement)
            '''{"score": 95, "feedback": "Good"}''',
            # ValidatorResponse (Brand)
            '''{"score": 95, "feedback": "Good"}''',
            # ValidatorResponse (Platform)
            '''{"score": 95, "feedback": "Good"}'''
        ]
        
        def side_effect(*args, **kwargs):
            mock = MagicMock()
            if responses:
                mock.text = responses.pop(0)
            else:
                mock.text = '''{"score": 95, "feedback": "Good"}'''
            return mock
            
        mock_instance.models.generate_content.side_effect = side_effect
        
        # Also mock RenderEngine to bypass FFmpeg dependency
        with patch("src.renderer.engine.RenderEngine") as MockRenderEngine:
            mock_engine_instance = MagicMock()
            mock_engine_instance.render.return_value = "mock_video.mp4"
            MockRenderEngine.return_value = mock_engine_instance
            
            # Also mock TelegramSender and Managers
            with patch("src.telegram.sender.TelegramSender") as MockSender, \
                 patch("src.publishing.manager.PublishingManager") as MockPublishingManager, \
                 patch("src.analytics.manager.AnalyticsManager") as MockAnalyticsManager, \
                 patch("src.workflow.workers._run_learning") as MockLearning:
                MockSender.send_review_package.return_value = True
                
                def mock_publish(job_id):
                    from src.workflow.events import event_bus, Event, EventType
                    event_bus.emit(Event(event_type=EventType.YOUTUBE_UPLOAD_COMPLETED, job_id=job_id))
                    event_bus.emit(Event(event_type=EventType.INSTAGRAM_UPLOAD_COMPLETED, job_id=job_id))
                    return True
                MockPublishingManager.publish.side_effect = mock_publish
                
                MockAnalyticsManager.collect_and_analyze.return_value = True
                MockLearning.return_value = {"status": "learning_complete"}
                
                yield mock_instance

def test_end_to_end_pipeline(tmp_path, mock_genai):
    # Use a temporary DB for tests
    db_path = str(tmp_path / "test_jobs.db")
    repo = JobRepository(db_path=db_path)
    
    # Re-initialize event_bus subscribers to prevent cross-test contamination
    event_bus._subscribers.clear()
    
    emitted_events = []
    
    # Listen to all events to track the pipeline BEFORE initializing dispatcher
    # so we can intercept them in order of definition/firing (mostly).
    # Since EventBus calls handlers in order of subscription, our spy runs first!
    def spy_handler(event: Event):
        emitted_events.append(event.event_type)
            
    for et in EventType:
        event_bus.subscribe(et, spy_handler)
        
    # Now initialize the dispatcher, it registers its handlers second
    sync_dispatcher = SyncDispatcher(repo)
    
    # Trigger the pipeline
    event_bus.emit(Event(event_type=EventType.MANUAL_GENERATE_REQUESTED, payload={"lesson_id": "test_lesson"}))
    
    # At this point, the pipeline should have progressed synchronously up to WAITING_REVIEW.
    # We now simulate the UI approval.
    jobs = repo.get_active_jobs()
    if jobs and jobs[0].state == WorkflowState.WAITING_REVIEW:
        event_bus.emit(Event(event_type=EventType.REVIEW_APPROVED, job_id=jobs[0].job_id))
    
    # Because of deep-first nested sync emission + simulated approval, the exact order of 'emitted_events' 
    # will match the call stack return order. To simplify, let's verify all expected events were emitted.
    expected_sequence = {
        EventType.MANUAL_GENERATE_REQUESTED,
        EventType.JOB_CREATED,
        EventType.SCRIPT_GENERATED,
        EventType.QA_COMPLETED,
        EventType.VISUAL_PLAN_READY,
        EventType.VIDEO_RENDERED,
        # SUBTITLES_READY skipped in MVP
        # VOICE_READY, THUMBNAILS_READY skipped in MVP
        # TELEGRAM_REVIEW_SENT skipped in MVP
        EventType.REVIEW_APPROVED, 
        EventType.YOUTUBE_UPLOAD_COMPLETED,
        EventType.INSTAGRAM_UPLOAD_COMPLETED,
        EventType.PUBLISH_SUCCEEDED,
        EventType.ANALYTICS_COLLECTION_STARTED,
        EventType.ANALYTICS_COMPLETE,
        EventType.LEARNING_STARTED,
        EventType.LEARNING_COMPLETE,
        EventType.WORKFLOW_COMPLETED
    }
    
    emitted_set = set(emitted_events)
    assert expected_sequence.issubset(emitted_set)
    
    jobs = sync_dispatcher.repo.get_active_jobs()
    assert len(jobs) == 0 # COMPLETED is not active
    
    # We need to fetch by job_id, let's grab it from the emitted events if possible
    # But since we just want to prove it hits completed, the events list proves it.
