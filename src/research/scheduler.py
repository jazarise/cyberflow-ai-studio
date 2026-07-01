import logging
import threading
import time
import schedule
import uuid
from src.workflow.events import event_bus, Event, EventType
from src.workflow.models import Job, JobType, WorkflowState
from src.workflow.jobs import JobRepository

logger = logging.getLogger(__name__)

class ResearchScheduler:
    def __init__(self, repo: JobRepository):
        self.repo = repo
        self._stop_event = threading.Event()
        self._thread = None

    def _trigger_research(self, source_type: str):
        logger.info(f"Scheduled trigger for research: {source_type}")
        job_id = str(uuid.uuid4())
        job = Job(job_id=job_id, job_type=JobType.RESEARCH, lesson_id="research_run", state=WorkflowState.PENDING)
        job.data["source_type"] = source_type
        self.repo.create_job(job)
        
        event_bus.emit(Event(event_type=EventType.RESEARCH_STARTED, job_id=job_id, payload={"source_type": source_type}))

    def start(self):
        # Mock schedule for MVP
        schedule.every(1).hours.do(self._trigger_research, source_type="news")
        schedule.every().day.at("00:00").do(self._trigger_research, source_type="curriculum")
        
        def run_schedule():
            while not self._stop_event.is_set():
                schedule.run_pending()
                time.sleep(1)
                
        self._thread = threading.Thread(target=run_schedule, daemon=True)
        self._thread.start()
        logger.info("Research Scheduler started.")

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join()
        logger.info("Research Scheduler stopped.")
