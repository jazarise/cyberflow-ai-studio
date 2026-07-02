import sqlite3
import json
import uuid
from enum import Enum
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from src.workflow.config import config

class ContentDifficulty(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"

class ContentDuration(str, Enum):
    SEC_30 = "30 sec"
    SEC_60 = "60 sec"
    MIN_3 = "3 min"
    MIN_5 = "5 min"
    MIN_10 = "10 min"

class ContentStyle(str, Enum):
    EDUCATIONAL = "Educational"
    STORYTELLING = "Storytelling"
    TUTORIAL = "Tutorial"
    WHITEBOARD = "Whiteboard"
    EXAM_PREP = "Exam Prep"

class ContentStatus(str, Enum):
    QUEUED = "QUEUED"
    RESEARCHING = "RESEARCHING"
    RESEARCH_COMPLETED = "RESEARCH_COMPLETED"
    RESEARCH_FAILED = "RESEARCH_FAILED"
    GENERATING_SCRIPT = "GENERATING_SCRIPT"
    SCRIPT_READY = "SCRIPT_READY"
    SCRIPT_FAILED = "SCRIPT_FAILED"
    VERIFYING_FACTS = "VERIFYING_FACTS"
    VERIFICATION_COMPLETED = "VERIFICATION_COMPLETED"
    VERIFICATION_FAILED = "VERIFICATION_FAILED"
    REVIEWING_SCRIPT = "REVIEWING_SCRIPT"
    REVIEW_COMPLETED = "REVIEW_COMPLETED"
    REVIEW_FAILED = "REVIEW_FAILED"
    GENERATING_PRODUCTION_PLAN = "GENERATING_PRODUCTION_PLAN"
    PRODUCTION_READY = "PRODUCTION_READY"
    PRODUCTION_PLAN_FAILED = "PRODUCTION_PLAN_FAILED"
    GENERATING_ASSETS = "GENERATING_ASSETS"
    ASSETS_READY = "ASSETS_READY"
    ASSET_GENERATION_FAILED = "ASSET_GENERATION_FAILED"
    RENDERING = "RENDERING"
    VIDEO_READY = "VIDEO_READY"
    RENDER_FAILED = "RENDER_FAILED"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    PUBLISH_FAILED = "PUBLISH_FAILED"
    REPURPOSING = "REPURPOSING"
    REPURPOSE_COMPLETED = "REPURPOSE_COMPLETED"
    REPURPOSE_FAILED = "REPURPOSE_FAILED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ContentStage(str, Enum):
    TOPIC_RECEIVED = "TOPIC_RECEIVED"
    RESEARCH_STARTED = "RESEARCH_STARTED"
    RESEARCH_COLLECTED = "RESEARCH_COLLECTED"
    KNOWLEDGE_BUILT = "KNOWLEDGE_BUILT"
    SCRIPT_GENERATING = "SCRIPT_GENERATING"
    SCRIPT_GENERATED = "SCRIPT_GENERATED"
    FACT_VERIFICATION_STARTED = "FACT_VERIFICATION_STARTED"
    FACT_VERIFICATION_COMPLETED = "FACT_VERIFICATION_COMPLETED"
    SCRIPT_REVIEWING = "SCRIPT_REVIEWING"
    SCRIPT_REVIEWED = "SCRIPT_REVIEWED"
    BLUEPRINT_GENERATING = "BLUEPRINT_GENERATING"
    BLUEPRINT_GENERATED = "BLUEPRINT_GENERATED"
    ASSETS_GENERATING = "ASSETS_GENERATING"
    ASSETS_GENERATED = "ASSETS_GENERATED"
    RENDERING_VIDEO = "RENDERING_VIDEO"
    VIDEO_RENDERED = "VIDEO_RENDERED"
    PUBLISHING_VIDEO = "PUBLISHING_VIDEO"
    VIDEO_PUBLISHED = "VIDEO_PUBLISHED"
    MASTER_CONTENT_GENERATING = "MASTER_CONTENT_GENERATING"
    MASTER_CONTENT_GENERATED = "MASTER_CONTENT_GENERATED"
    VARIANTS_GENERATING = "VARIANTS_GENERATING"
    VARIANTS_GENERATED = "VARIANTS_GENERATED"
    # Future stages can be added here

class ContentJob(BaseModel):
    id: str
    topic: str
    difficulty: ContentDifficulty
    duration: ContentDuration
    style: ContentStyle
    language: str = "English"
    status: ContentStatus = ContentStatus.QUEUED
    current_stage: ContentStage = ContentStage.TOPIC_RECEIVED
    
    # Generated Output
    title: Optional[str] = None
    hook: Optional[str] = None
    script: Optional[str] = None
    token_usage: Optional[int] = None
    model: Optional[str] = None
    generation_time: Optional[float] = None
    generated_at: Optional[datetime] = None

    # Review Output
    reviewed_script: Optional[str] = None
    technical_score: Optional[int] = None
    grammar_score: Optional[int] = None
    engagement_score: Optional[int] = None
    education_score: Optional[int] = None
    overall_score: Optional[int] = None
    review_notes: Optional[str] = None
    review_model: Optional[str] = None
    review_time: Optional[float] = None
    reviewed_at: Optional[datetime] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ContentJobCreate(BaseModel):
    topic: str = Field(..., min_length=2, max_length=150)
    difficulty: ContentDifficulty
    duration: ContentDuration
    style: ContentStyle
    language: str = "English"

    @validator('topic')
    def trim_topic(cls, v):
        if v:
            v = v.strip()
            if len(v) < 2:
                raise ValueError("topic must be at least 2 characters after trimming")
        return v

class ContentRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_jobs (
                    id TEXT PRIMARY KEY,
                    topic TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    duration TEXT NOT NULL,
                    style TEXT NOT NULL,
                    language TEXT NOT NULL,
                    status TEXT NOT NULL,
                    current_stage TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    title TEXT,
                    hook TEXT,
                    script TEXT,
                    token_usage INTEGER,
                    model TEXT,
                    generation_time REAL,
                    generated_at TEXT,
                    reviewed_script TEXT,
                    technical_score INTEGER,
                    grammar_score INTEGER,
                    engagement_score INTEGER,
                    education_score INTEGER,
                    overall_score INTEGER,
                    review_notes TEXT,
                    review_model TEXT,
                    review_time REAL,
                    reviewed_at TEXT
                )
            ''')
            # Handle migrations gracefully if upgrading from Stage 1/2 schema
            cursor = conn.execute("PRAGMA table_info(content_jobs)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'title' not in columns:
                conn.execute("ALTER TABLE content_jobs ADD COLUMN title TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN hook TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN script TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN token_usage INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN model TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN generation_time REAL")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN generated_at TEXT")
            if 'reviewed_script' not in columns:
                conn.execute("ALTER TABLE content_jobs ADD COLUMN reviewed_script TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN technical_score INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN grammar_score INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN engagement_score INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN education_score INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN overall_score INTEGER")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN review_notes TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN review_model TEXT")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN review_time REAL")
                conn.execute("ALTER TABLE content_jobs ADD COLUMN reviewed_at TEXT")
            conn.commit()

    def create_job(self, request: ContentJobCreate) -> ContentJob:
        job = ContentJob(
            id=str(uuid.uuid4()),
            topic=request.topic,
            difficulty=request.difficulty,
            duration=request.duration,
            style=request.style,
            language=request.language
        )
        with self._get_conn() as conn:
            conn.execute(
                '''INSERT INTO content_jobs 
                   (id, topic, difficulty, duration, style, language, status, current_stage, created_at, updated_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    job.id, job.topic, job.difficulty.value, job.duration.value, job.style.value,
                    job.language, job.status.value, job.current_stage.value,
                    job.created_at.isoformat(), job.updated_at.isoformat()
                )
            )
            conn.commit()
        return job

    def _row_to_job(self, row) -> ContentJob:
        return ContentJob(
            id=row[0], topic=row[1], difficulty=ContentDifficulty(row[2]),
            duration=ContentDuration(row[3]), style=ContentStyle(row[4]),
            language=row[5], status=ContentStatus(row[6]), current_stage=ContentStage(row[7]),
            created_at=datetime.fromisoformat(row[8]), updated_at=datetime.fromisoformat(row[9]),
            title=row[10], hook=row[11], script=row[12], token_usage=row[13],
            model=row[14], generation_time=row[15], 
            generated_at=datetime.fromisoformat(row[16]) if row[16] else None,
            reviewed_script=row[17], technical_score=row[18], grammar_score=row[19],
            engagement_score=row[20], education_score=row[21], overall_score=row[22],
            review_notes=row[23], review_model=row[24], review_time=row[25],
            reviewed_at=datetime.fromisoformat(row[26]) if (len(row) > 26 and row[26]) else None
        )

    def get_job(self, job_id: str) -> Optional[ContentJob]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_jobs WHERE id = ?', (job_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_job(row)
        return None

    def get_all_jobs(self) -> List[ContentJob]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_jobs ORDER BY created_at DESC')
            rows = cursor.fetchall()
            return [self._row_to_job(row) for row in rows]

    def update_job_status(self, job_id: str, status: ContentStatus, stage: Optional[ContentStage] = None):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            if stage:
                conn.execute('UPDATE content_jobs SET status = ?, current_stage = ?, updated_at = ? WHERE id = ?',
                             (status.value, stage.value, now, job_id))
            else:
                conn.execute('UPDATE content_jobs SET status = ?, updated_at = ? WHERE id = ?',
                             (status.value, now, job_id))
            conn.commit()

    def update_job_content(self, job_id: str, title: str, hook: str, script: str, token_usage: int, model: str, generation_time: float):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            conn.execute('''
                UPDATE content_jobs 
                SET status = ?, current_stage = ?, updated_at = ?,
                    title = ?, hook = ?, script = ?, token_usage = ?, model = ?, generation_time = ?, generated_at = ?
                WHERE id = ?
            ''', (
                ContentStatus.SCRIPT_READY.value, ContentStage.SCRIPT_GENERATED.value, now,
                title, hook, script, token_usage, model, generation_time, now, job_id
            ))
            conn.commit()

    def update_job_review(self, job_id: str, reviewed_script: str, technical_score: int, 
                          grammar_score: int, engagement_score: int, education_score: int, 
                          overall_score: int, review_notes: str, review_model: str, review_time: float):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            conn.execute('''
                UPDATE content_jobs 
                SET status = ?, current_stage = ?, updated_at = ?,
                    reviewed_script = ?, technical_score = ?, grammar_score = ?, 
                    engagement_score = ?, education_score = ?, overall_score = ?, 
                    review_notes = ?, review_model = ?, review_time = ?, reviewed_at = ?
                WHERE id = ?
            ''', (
                ContentStatus.REVIEW_COMPLETED.value, ContentStage.SCRIPT_REVIEWED.value, now,
                reviewed_script, technical_score, grammar_score, engagement_score, 
                education_score, overall_score, review_notes, review_model, review_time, now, job_id
            ))
            conn.commit()

    def apply_review_action(self, job_id: str, action: str, modified_script: Optional[str] = None):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            
            if action == 'accept':
                # The reviewed_script (or modified_script) becomes the main script
                # We can update `script` = `reviewed_script` or keep `reviewed_script` as is.
                # Since downstream uses `script`, let's update `script`.
                cursor = conn.execute('SELECT reviewed_script FROM content_jobs WHERE id = ?', (job_id,))
                row = cursor.fetchone()
                if row:
                    final_script = modified_script if modified_script else row[0]
                    conn.execute('''
                        UPDATE content_jobs 
                        SET script = ?, status = ?, current_stage = ?, updated_at = ?
                        WHERE id = ?
                    ''', (final_script, ContentStatus.SCRIPT_READY.value, ContentStage.SCRIPT_REVIEWED.value, now, job_id))
            
            elif action == 'reject':
                # Revert to SCRIPT_READY, wipe the review to start fresh or just leave it
                conn.execute('''
                        UPDATE content_jobs 
                        SET status = ?, current_stage = ?, updated_at = ?
                        WHERE id = ?
                    ''', (ContentStatus.SCRIPT_READY.value, ContentStage.SCRIPT_GENERATED.value, now, job_id))
                    
            conn.commit()
