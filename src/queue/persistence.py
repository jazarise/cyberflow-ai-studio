import sqlite3
import json
from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime, timezone, timedelta
from .models import QueueJob, QueueType, Priority
from .config import config

class BaseQueueStorage(ABC):
    @abstractmethod
    def enqueue(self, job: QueueJob): pass

    @abstractmethod
    def dequeue(self, queue_type: QueueType, worker_id: str, lock_timeout: int) -> Optional[QueueJob]: pass

    @abstractmethod
    def update_job(self, job: QueueJob): pass

    @abstractmethod
    def release_lock(self, job_id: str): pass

class SQLiteQueueStorage(BaseQueueStorage):
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS queue_jobs (
                    job_id TEXT PRIMARY KEY,
                    lesson_id TEXT NOT NULL,
                    queue_type TEXT NOT NULL,
                    priority INTEGER NOT NULL,
                    retry_count INTEGER NOT NULL,
                    next_retry_at TEXT,
                    locked_at TEXT,
                    locked_by TEXT,
                    last_error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
            ''')
            conn.commit()

    def _row_to_job(self, row) -> QueueJob:
        return QueueJob(
            job_id=row[0], lesson_id=row[1], queue_type=QueueType(row[2]),
            priority=Priority(row[3]), retry_count=row[4],
            next_retry_at=datetime.fromisoformat(row[5]) if row[5] else None,
            locked_at=datetime.fromisoformat(row[6]) if row[6] else None,
            locked_by=row[7], last_error=row[8],
            created_at=datetime.fromisoformat(row[9]),
            updated_at=datetime.fromisoformat(row[10]),
            payload=json.loads(row[11])
        )

    def enqueue(self, job: QueueJob):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                '''INSERT INTO queue_jobs 
                   (job_id, lesson_id, queue_type, priority, retry_count, next_retry_at, 
                    locked_at, locked_by, last_error, created_at, updated_at, payload) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (job.job_id, job.lesson_id, job.queue_type.value, job.priority.value,
                 job.retry_count, job.next_retry_at.isoformat() if job.next_retry_at else None,
                 job.locked_at.isoformat() if job.locked_at else None, job.locked_by,
                 job.last_error, job.created_at.isoformat(), job.updated_at.isoformat(),
                 json.dumps(job.payload))
            )
            conn.commit()

    def update_job(self, job: QueueJob):
        job.updated_at = datetime.now(timezone.utc)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                '''UPDATE queue_jobs SET 
                   queue_type = ?, priority = ?, retry_count = ?, next_retry_at = ?,
                   locked_at = ?, locked_by = ?, last_error = ?, updated_at = ?, payload = ?
                   WHERE job_id = ?''',
                (job.queue_type.value, job.priority.value, job.retry_count,
                 job.next_retry_at.isoformat() if job.next_retry_at else None,
                 job.locked_at.isoformat() if job.locked_at else None, job.locked_by,
                 job.last_error, job.updated_at.isoformat(), json.dumps(job.payload),
                 job.job_id)
            )
            conn.commit()

    def dequeue(self, queue_type: QueueType, worker_id: str, lock_timeout: int) -> Optional[QueueJob]:
        now = datetime.now(timezone.utc)
        timeout_threshold = (now - timedelta(seconds=lock_timeout)).isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            # Atomic lock via UPDATE ... RETURNING (requires SQLite 3.35+)
            # Find the highest priority job that is either unlocked OR lock has expired
            # AND its next_retry_at is in the past (or NULL)
            cursor = conn.execute(
                f'''
                UPDATE queue_jobs 
                SET locked_at = ?, locked_by = ?
                WHERE job_id = (
                    SELECT job_id FROM queue_jobs
                    WHERE queue_type = ? 
                    AND (locked_at IS NULL OR locked_at < ?)
                    AND (next_retry_at IS NULL OR next_retry_at <= ?)
                    ORDER BY priority DESC, created_at ASC
                    LIMIT 1
                )
                RETURNING *
                ''',
                (now.isoformat(), worker_id, queue_type.value, timeout_threshold, now.isoformat())
            )
            row = cursor.fetchone()
            if row:
                conn.commit()
                return self._row_to_job(row)
        return None

    def release_lock(self, job_id: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE queue_jobs SET locked_at = NULL, locked_by = NULL WHERE job_id = ?", (job_id,))
            conn.commit()
