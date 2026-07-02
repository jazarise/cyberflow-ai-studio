import sqlite3
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json
from src.workflow.config import config

class MasterContent(BaseModel):
    job_id: str
    title: str
    summary: str
    learning_objectives: List[str]
    sections: List[Dict[str, Any]]
    examples: List[str]
    commands: List[str]
    diagrams: List[str]
    quiz: List[Dict[str, Any]]
    references: List[str]
    keywords: List[str]
    difficulty: str
    duration: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ContentVariant(BaseModel):
    id: Optional[int] = None
    job_id: str
    variant_type: str  # e.g., 'shorts', 'blog', 'carousel', 'linkedin', 'twitter', 'telegram', 'pdf', 'flashcards'
    status: str  # e.g., 'GENERATING', 'READY', 'FAILED', 'PUBLISHED'
    content: str  # The actual markdown/text content
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class RepurposeRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS master_content (
                    job_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT,
                    learning_objectives TEXT,
                    sections TEXT,
                    examples TEXT,
                    commands TEXT,
                    diagrams TEXT,
                    quiz TEXT,
                    references_json TEXT,
                    keywords TEXT,
                    difficulty TEXT,
                    duration TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_variants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    variant_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(job_id, variant_type)
                )
            ''')
            conn.commit()

    def save_master_content(self, mc: MasterContent):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO master_content 
                (job_id, title, summary, learning_objectives, sections, examples, commands, diagrams, quiz, references_json, keywords, difficulty, duration, created_at, updated_at) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    title=excluded.title,
                    summary=excluded.summary,
                    learning_objectives=excluded.learning_objectives,
                    sections=excluded.sections,
                    examples=excluded.examples,
                    commands=excluded.commands,
                    diagrams=excluded.diagrams,
                    quiz=excluded.quiz,
                    references_json=excluded.references_json,
                    keywords=excluded.keywords,
                    difficulty=excluded.difficulty,
                    duration=excluded.duration,
                    updated_at=excluded.updated_at
            ''', (
                mc.job_id, mc.title, mc.summary, 
                json.dumps(mc.learning_objectives), json.dumps(mc.sections), 
                json.dumps(mc.examples), json.dumps(mc.commands), 
                json.dumps(mc.diagrams), json.dumps(mc.quiz), 
                json.dumps(mc.references), json.dumps(mc.keywords), 
                mc.difficulty, mc.duration, 
                mc.created_at.isoformat(), datetime.utcnow().isoformat()
            ))
            conn.commit()

    def get_master_content(self, job_id: str) -> Optional[MasterContent]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM master_content WHERE job_id = ?', (job_id,))
            row = cursor.fetchone()
            if row:
                return MasterContent(
                    job_id=row[0],
                    title=row[1],
                    summary=row[2],
                    learning_objectives=json.loads(row[3]) if row[3] else [],
                    sections=json.loads(row[4]) if row[4] else [],
                    examples=json.loads(row[5]) if row[5] else [],
                    commands=json.loads(row[6]) if row[6] else [],
                    diagrams=json.loads(row[7]) if row[7] else [],
                    quiz=json.loads(row[8]) if row[8] else [],
                    references=json.loads(row[9]) if row[9] else [],
                    keywords=json.loads(row[10]) if row[10] else [],
                    difficulty=row[11],
                    duration=row[12],
                    created_at=datetime.fromisoformat(row[13]),
                    updated_at=datetime.fromisoformat(row[14])
                )
        return None

    def save_variant(self, variant: ContentVariant):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO content_variants 
                (job_id, variant_type, status, content, metadata, created_at, updated_at) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id, variant_type) DO UPDATE SET
                    status=excluded.status,
                    content=excluded.content,
                    metadata=excluded.metadata,
                    updated_at=excluded.updated_at
            ''', (
                variant.job_id, variant.variant_type, variant.status, 
                variant.content, json.dumps(variant.metadata), 
                variant.created_at.isoformat(), datetime.utcnow().isoformat()
            ))
            conn.commit()

    def get_variants(self, job_id: str) -> List[ContentVariant]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_variants WHERE job_id = ? ORDER BY created_at ASC', (job_id,))
            rows = cursor.fetchall()
            return [
                ContentVariant(
                    id=row[0],
                    job_id=row[1],
                    variant_type=row[2],
                    status=row[3],
                    content=row[4],
                    metadata=json.loads(row[5]) if row[5] else {},
                    created_at=datetime.fromisoformat(row[6]),
                    updated_at=datetime.fromisoformat(row[7])
                ) for row in rows
            ]
