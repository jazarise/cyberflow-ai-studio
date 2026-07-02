import sqlite3
import uuid
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class ContentVersion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    version_type: str  # e.g., 'script', 'blueprint'
    content: str       # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow)

class VersionRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_versions (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    version_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def save_version(self, job_id: str, version_type: str, content: str) -> ContentVersion:
        version = ContentVersion(job_id=job_id, version_type=version_type, content=content)
        with self._get_conn() as conn:
            conn.execute(
                '''INSERT INTO content_versions (id, job_id, version_type, content, created_at) 
                   VALUES (?, ?, ?, ?, ?)''',
                (version.id, version.job_id, version.version_type, version.content, version.created_at.isoformat())
            )
            conn.commit()
        return version

    def get_versions(self, job_id: str, version_type: Optional[str] = None) -> List[ContentVersion]:
        versions = []
        with self._get_conn() as conn:
            if version_type:
                cursor = conn.execute('SELECT * FROM content_versions WHERE job_id = ? AND version_type = ? ORDER BY created_at DESC', (job_id, version_type))
            else:
                cursor = conn.execute('SELECT * FROM content_versions WHERE job_id = ? ORDER BY created_at DESC', (job_id,))
                
            for row in cursor.fetchall():
                versions.append(ContentVersion(
                    id=row[0], job_id=row[1], version_type=row[2],
                    content=row[3], created_at=datetime.fromisoformat(row[4])
                ))
        return versions
