from typing import Optional
from src.database.connection import get_db_connection
from src.database.models import JobModel

class JobsRepository:
    @staticmethod
    def create(job: JobModel):
        with get_db_connection() as conn:
            conn.execute(
                '''INSERT INTO jobs (job_id, lesson_id, current_state, start_time, assigned_platforms) 
                   VALUES (?, ?, ?, ?, ?)''',
                (job.job_id, job.lesson_id, job.current_state, job.start_time, job.assigned_platforms)
            )

    @staticmethod
    def get(job_id: str) -> Optional[JobModel]:
        with get_db_connection() as conn:
            cursor = conn.execute('SELECT * FROM jobs WHERE job_id = ?', (job_id,))
            row = cursor.fetchone()
            if row:
                return JobModel(**dict(row))
        return None
