import time
import logging
from typing import Dict, List, Optional
from .models import WorkerNode, WorkerStatus

logger = logging.getLogger(__name__)

class WorkerRegistry:
    def __init__(self, timeout_seconds: int = 30):
        self.workers: Dict[str, WorkerNode] = {}
        self.timeout_seconds = timeout_seconds

    def register(self, worker: WorkerNode):
        worker.last_heartbeat = time.time()
        self.workers[worker.worker_id] = worker
        logger.info(f"Registered worker: {worker.worker_id}")

    def heartbeat(self, worker_id: str):
        if worker_id in self.workers:
            self.workers[worker_id].last_heartbeat = time.time()
            if self.workers[worker_id].status == WorkerStatus.OFFLINE:
                self.workers[worker_id].status = WorkerStatus.IDLE

    def set_status(self, worker_id: str, status: WorkerStatus, job_id: Optional[str] = None):
        if worker_id in self.workers:
            self.workers[worker_id].status = status
            self.workers[worker_id].current_job_id = job_id

    def get_idle_workers(self) -> List[WorkerNode]:
        now = time.time()
        idle_workers = []
        
        for w_id, worker in list(self.workers.items()):
            # Check timeout
            if now - worker.last_heartbeat > self.timeout_seconds:
                worker.status = WorkerStatus.OFFLINE
                continue
                
            if worker.status == WorkerStatus.IDLE:
                idle_workers.append(worker)
                
        return idle_workers
