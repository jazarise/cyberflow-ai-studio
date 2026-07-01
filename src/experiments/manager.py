import logging
from typing import Dict, Any

from .models import ExperimentRecord
from .planner import ExperimentPlanner
from .generator import VariantGenerator
from .scheduler import ExperimentScheduler
from .analyzer import ExperimentAnalyzer
from .selector import WinnerSelector
from .storage import ExperimentStorage
from src.workflow.events import event_bus, Event, EventType
from src.workflow.jobs import JobRepository

logger = logging.getLogger(__name__)

class ExperimentManager:
    def __init__(self):
        self.planner = ExperimentPlanner()
        self.generator = VariantGenerator()
        self.scheduler = ExperimentScheduler()
        self.analyzer = ExperimentAnalyzer()
        self.selector = WinnerSelector()
        self.storage = ExperimentStorage()
        self.repo = JobRepository()

    def plan_experiment(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found")
            
        config = self.planner.plan(job.data, job_id)
        if not config:
            return None # Fallback to standard publishing
            
        record = ExperimentRecord(experiment_id=config.experiment_id, config=config)
        self.storage.save(record)
        
        # Save experiment ID to job
        job.data["experiment_id"] = config.experiment_id
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_CREATED, job_id=job_id, payload={"experiment_id": config.experiment_id}))
        return {"_cancel_success": True}

    def generate_variants(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        exp_id = job.data.get("experiment_id")
        record = self.storage.load(exp_id)
        
        variants = self.generator.generate(record.config, job.data)
        record.variants = variants
        self.storage.save(record)
        
        event_bus.emit(Event(event_type=EventType.VARIANTS_READY, job_id=job_id, payload={"experiment_id": exp_id}))
        return {"_cancel_success": True}

    def schedule_experiment(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        exp_id = job.data.get("experiment_id")
        record = self.storage.load(exp_id)
        
        record = self.scheduler.schedule(record)
        self.storage.save(record)
        
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_STARTED, job_id=job_id, payload={"experiment_id": exp_id}))
        
        # SIMULATION FOR MVP: Immediately trigger completion
        logger.info(f"Simulating experiment run for {exp_id}...")
        event_bus.emit(Event(event_type=EventType.EXPERIMENT_COMPLETED, job_id=job_id, payload={"experiment_id": exp_id}))
        
        return {"_cancel_success": True}

    def analyze_experiment(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        exp_id = job.data.get("experiment_id")
        record = self.storage.load(exp_id)
        
        # Analyze
        result = self.analyzer.analyze(record)
        record.result = result
        record.status = "COMPLETED"
        self.storage.save(record)
        
        # Select Winner
        winner = self.selector.select_winner(record)
        job.data["winning_variant"] = winner.model_dump()
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.WINNER_SELECTED, job_id=job_id, payload={"experiment_id": exp_id, "winner": winner.variant_id}))
        return {"_cancel_success": True}
