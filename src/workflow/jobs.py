import sqlite3
import json
from datetime import datetime
from typing import Optional, List
from .models import Job, WorkflowState
from .config import config

class JobRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    lesson_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    retry_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    data TEXT NOT NULL
                )
            ''')
            conn.commit()

    def create_job(self, job: Job):
        with self._get_conn() as conn:
            conn.execute(
                'INSERT INTO jobs (job_id, lesson_id, state, retry_count, created_at, updated_at, data) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (job.job_id, job.lesson_id, job.state.value, job.retry_count, job.created_at.isoformat(), job.updated_at.isoformat(), json.dumps(job.data))
            )
            conn.commit()

    def get_job(self, job_id: str) -> Optional[Job]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM jobs WHERE job_id = ?', (job_id,))
            row = cursor.fetchone()
            if row:
                return Job(
                    job_id=row[0], lesson_id=row[1], state=WorkflowState(row[2]),
                    retry_count=row[3], created_at=datetime.fromisoformat(row[4]),
                    updated_at=datetime.fromisoformat(row[5]), data=json.loads(row[6])
                )
        return None

    def update_job_state(self, job_id: str, new_state: WorkflowState, data: dict = None):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            if data is not None:
                conn.execute('UPDATE jobs SET state = ?, updated_at = ?, data = ? WHERE job_id = ?', 
                             (new_state.value, now, json.dumps(data), job_id))
            else:
                conn.execute('UPDATE jobs SET state = ?, updated_at = ? WHERE job_id = ?', 
                             (new_state.value, now, job_id))
            conn.commit()

    def update_job_data(self, job_id: str, data: dict):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            conn.execute('UPDATE jobs SET updated_at = ?, data = ? WHERE job_id = ?', 
                         (now, json.dumps(data), job_id))
            conn.commit()

    def get_active_jobs(self) -> List[Job]:
        active_states = [
            WorkflowState.PENDING.value, WorkflowState.LESSON_SELECTED.value,
            WorkflowState.GENERATING_CONTENT.value, WorkflowState.CONTENT_GENERATED.value,
            WorkflowState.RENDERING.value, WorkflowState.RENDERED.value,
            WorkflowState.WAITING_REVIEW.value, WorkflowState.PUBLISHING.value
        ]
        placeholders = ','.join('?' * len(active_states))
        with self._get_conn() as conn:
            cursor = conn.execute(f'SELECT * FROM jobs WHERE state IN ({placeholders})', active_states)
            rows = cursor.fetchall()
            return [
                Job(
                    job_id=row[0], lesson_id=row[1], state=WorkflowState(row[2]),
                    retry_count=row[3], created_at=datetime.fromisoformat(row[4]),
                    updated_at=datetime.fromisoformat(row[5]), data=json.loads(row[6])
                ) for row in rows
            ]
