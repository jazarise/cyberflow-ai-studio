import sqlite3
import json
import uuid
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class KnowledgeChunk(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    topic: str
    category: str  # e.g., "Definition", "Command", "RFC"
    content: str
    source: str
    confidence_score: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

class FactCheckResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    statement: str
    is_supported: bool
    confidence_score: int
    matched_sources: List[str]
    explanation: str

class ResearchRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS knowledge_chunks (
                    id TEXT PRIMARY KEY,
                    topic TEXT NOT NULL,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    confidence_score INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS fact_checks (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    statement TEXT NOT NULL,
                    is_supported BOOLEAN NOT NULL,
                    confidence_score INTEGER NOT NULL,
                    matched_sources TEXT NOT NULL,
                    explanation TEXT NOT NULL
                )
            ''')
            conn.commit()

    def save_knowledge(self, chunk: KnowledgeChunk):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO knowledge_chunks (id, topic, category, content, source, confidence_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                chunk.id, chunk.topic, chunk.category, chunk.content, 
                chunk.source, chunk.confidence_score, chunk.created_at.isoformat()
            ))
            conn.commit()

    def get_knowledge_for_topic(self, topic: str) -> List[KnowledgeChunk]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM knowledge_chunks WHERE topic = ? ORDER BY created_at DESC', (topic,))
            rows = cursor.fetchall()
            return [
                KnowledgeChunk(
                    id=row[0], topic=row[1], category=row[2], content=row[3],
                    source=row[4], confidence_score=row[5], created_at=datetime.fromisoformat(row[6])
                ) for row in rows
            ]

    def save_fact_check(self, result: FactCheckResult):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO fact_checks (id, job_id, statement, is_supported, confidence_score, matched_sources, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                result.id, result.job_id, result.statement, result.is_supported, 
                result.confidence_score, json.dumps(result.matched_sources), result.explanation
            ))
            conn.commit()

    def get_fact_checks(self, job_id: str) -> List[FactCheckResult]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM fact_checks WHERE job_id = ?', (job_id,))
            rows = cursor.fetchall()
            return [
                FactCheckResult(
                    id=row[0], job_id=row[1], statement=row[2], is_supported=bool(row[3]),
                    confidence_score=row[4], matched_sources=json.loads(row[5]), explanation=row[6]
                ) for row in rows
            ]
