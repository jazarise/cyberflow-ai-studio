import logging
from typing import Dict, List
from .models import User

logger = logging.getLogger(__name__)

class ReviewManager:
    def __init__(self):
        # job_id -> list of user_ids who approved
        self.approvals: Dict[str, List[str]] = {}
        
    def add_approval(self, job_id: str, user: User):
        if job_id not in self.approvals:
            self.approvals[job_id] = []
        if user.id not in self.approvals[job_id]:
            self.approvals[job_id].append(user.id)
            logger.info(f"User {user.username} approved job {job_id}")
            
    def meets_policy(self, job_id: str, required_approvals: int = 1) -> bool:
        count = len(self.approvals.get(job_id, []))
        return count >= required_approvals
