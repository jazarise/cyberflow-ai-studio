import sqlite3
import uuid
import logging
from typing import List
from .models import PublishJob, JobStatus, Platform
from .config import config

logger = logging.getLogger(__name__)

class JobQueue:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS queue (
                    job_id TEXT PRIMARY KEY,
                    lesson_id TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    video_path TEXT NOT NULL,
                    thumbnail_path TEXT,
                    metadata_json_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    error_message TEXT
                )
            ''')
            conn.commit()

    def enqueue(self, lesson_id: str, platform: Platform, video_path: str, thumbnail_path: str, metadata_path: str) -> str:
        job_id = str(uuid.uuid4())
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                'INSERT INTO queue (job_id, lesson_id, platform, video_path, thumbnail_path, metadata_json_path, status) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (job_id, lesson_id, platform.value, video_path, thumbnail_path, metadata_path, JobStatus.PENDING.value)
            )
            conn.commit()
        logger.info(f"Enqueued {platform.value} job for lesson {lesson_id}")
        return job_id

    def get_pending_job(self) -> PublishJob:
        with sqlite3.connect(self.db_path) as conn:
            # Simple FIFO grab
            cursor = conn.execute('SELECT * FROM queue WHERE status = ? LIMIT 1', (JobStatus.PENDING.value,))
            row = cursor.fetchone()
            if row:
                # Mark as publishing so other workers don't grab it
                conn.execute('UPDATE queue SET status = ? WHERE job_id = ?', (JobStatus.PUBLISHING.value, row[0]))
                conn.commit()
                return PublishJob(
                    job_id=row[0], lesson_id=row[1], platform=Platform(row[2]),
                    video_path=row[3], thumbnail_path=row[4], metadata_json_path=row[5], status=JobStatus.PUBLISHING
                )
        return None

    def mark_completed(self, job_id: str, success: bool, error: str = None):
        status = JobStatus.SUCCESS.value if success else JobStatus.FAILED.value
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('UPDATE queue SET status = ?, error_message = ? WHERE job_id = ?', (status, error, job_id))
            conn.commit()
