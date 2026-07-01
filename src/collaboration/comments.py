import logging
from typing import Dict, List
import uuid
from datetime import datetime
from .models import Comment

logger = logging.getLogger(__name__)

class CommentManager:
    def __init__(self):
        # job_id -> list of comments
        self.comments: Dict[str, List[Comment]] = {}
        
    def add_comment(self, job_id: str, author_id: str, content: str, scene_id: str = None) -> Comment:
        if job_id not in self.comments:
            self.comments[job_id] = []
            
        comment = Comment(
            id=str(uuid.uuid4()),
            job_id=job_id,
            author_id=author_id,
            content=content,
            timestamp=str(datetime.now()),
            scene_id=scene_id
        )
        self.comments[job_id].append(comment)
        logger.info(f"Added comment to job {job_id}")
        return comment
        
    def get_comments(self, job_id: str) -> List[Comment]:
        return self.comments.get(job_id, [])
