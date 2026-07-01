import logging
from typing import Dict, List
import uuid
from .models import Task

logger = logging.getLogger(__name__)

class TaskManager:
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        
    def create_task(self, title: str, job_id: str, assignee_id: str) -> Task:
        task_id = str(uuid.uuid4())
        task = Task(id=task_id, title=title, job_id=job_id, assignee_id=assignee_id)
        self.tasks[task_id] = task
        logger.info(f"Created task: {title} for {assignee_id}")
        return task
        
    def complete_task(self, task_id: str):
        if task_id in self.tasks:
            self.tasks[task_id].status = "completed"
            logger.info(f"Completed task {task_id}")
