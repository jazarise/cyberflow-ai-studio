import uuid
from typing import Dict, Any, Optional
from .models import ExperimentConfig
import logging

logger = logging.getLogger(__name__)

class ExperimentPlanner:
    def __init__(self):
        # We only support metadata experiments for MVP
        self.supported_types = ["Title", "Thumbnail", "Description"]

    def plan(self, job_data: Dict[str, Any], job_id: str) -> Optional[ExperimentConfig]:
        """
        Determines what experiment to run based on the job data.
        For MVP, we just default to a Title experiment.
        """
        logger.info(f"Planning experiment for {job_id}")
        
        # Only run if it's explicitly enabled or we just default to running Title tests.
        # Let's say we always test Titles if not specified.
        experiment_type = job_data.get("requested_experiment", "Title")
        
        if experiment_type not in self.supported_types:
            logger.warning(f"Experiment type {experiment_type} is not supported.")
            return None
            
        config = ExperimentConfig(
            experiment_id=str(uuid.uuid4()),
            job_id=job_id,
            experiment_type=experiment_type,
            objective="Increase Click-Through Rate",
            success_metric="ctr",
            confidence_threshold=95.0,
            minimum_samples=1000
        )
        return config
