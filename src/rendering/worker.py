import time
import os
import logging
from .models import RenderJob, JobStatus

logger = logging.getLogger(__name__)

class RenderWorker:
    """Simulates a worker node executing a render job."""
    def __init__(self, worker_id: str, output_dir: str = "data/renders"):
        self.worker_id = worker_id
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def execute(self, job: RenderJob) -> bool:
        """Mocks rendering process."""
        logger.info(f"Worker {self.worker_id} starting render for {job.job_id}")
        job.status = JobStatus.RENDERING
        
        try:
            # Simulate asset download
            time.sleep(0.1)
            
            # Simulate rendering
            time.sleep(0.2)
            
            # Generate output artifact
            output_file = os.path.join(self.output_dir, f"{job.job_id}.mp4")
            with open(output_file, 'w') as f:
                f.write(f"Mock video data for job {job.job_id} resolution {job.resolution}")
                
            job.output_path = output_file
            return True
            
        except Exception as e:
            logger.error(f"Render failed on {self.worker_id}: {e}")
            return False
