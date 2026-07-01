import sqlite3
from typing import List, Dict
from .config import config

class PublishingHistory:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        
    def get_history(self, lesson_id: str = None) -> List[Dict]:
        """Returns the publishing history, optionally filtered by lesson_id."""
        query = "SELECT job_id, lesson_id, platform, status, error_message FROM queue"
        params = []
        if lesson_id:
            query += " WHERE lesson_id = ?"
            params.append(lesson_id)
            
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(query, params)
            columns = [col[0] for col in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
