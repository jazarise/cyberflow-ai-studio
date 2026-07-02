import sqlite3
import uuid
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class ContentAnalytics(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    youtube_video_id: Optional[str] = None
    views: int = 0
    watch_time: float = 0.0
    avg_view_duration: float = 0.0
    retention: float = 0.0
    ctr: float = 0.0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    subscriber_gain: int = 0
    ai_insights: Optional[str] = None
    snapshot_date: datetime = Field(default_factory=datetime.utcnow)

class AnalyticsRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_analytics (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    youtube_video_id TEXT,
                    views INTEGER,
                    watch_time REAL,
                    avg_view_duration REAL,
                    retention REAL,
                    ctr REAL,
                    likes INTEGER,
                    comments INTEGER,
                    shares INTEGER,
                    subscriber_gain INTEGER,
                    ai_insights TEXT,
                    snapshot_date TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def _row_to_analytics(self, row) -> ContentAnalytics:
        return ContentAnalytics(
            id=row[0], job_id=row[1], youtube_video_id=row[2],
            views=row[3], watch_time=row[4], avg_view_duration=row[5],
            retention=row[6], ctr=row[7], likes=row[8], comments=row[9],
            shares=row[10], subscriber_gain=row[11], ai_insights=row[12],
            snapshot_date=datetime.fromisoformat(row[13])
        )

    def save_analytics(self, analytics: ContentAnalytics) -> ContentAnalytics:
        with self._get_conn() as conn:
            conn.execute(
                '''INSERT OR REPLACE INTO content_analytics 
                   (id, job_id, youtube_video_id, views, watch_time, avg_view_duration, retention, ctr, likes, comments, shares, subscriber_gain, ai_insights, snapshot_date) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    analytics.id, analytics.job_id, analytics.youtube_video_id,
                    analytics.views, analytics.watch_time, analytics.avg_view_duration,
                    analytics.retention, analytics.ctr, analytics.likes,
                    analytics.comments, analytics.shares, analytics.subscriber_gain,
                    analytics.ai_insights, analytics.snapshot_date.isoformat()
                )
            )
            conn.commit()
        return analytics

    def get_latest_analytics(self, job_id: str) -> Optional[ContentAnalytics]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_analytics WHERE job_id = ? ORDER BY snapshot_date DESC LIMIT 1', (job_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_analytics(row)
            return None

import random
import asyncio

class MockYouTubeAnalytics:
    async def fetch_analytics(self, job_id: str, video_id: str) -> ContentAnalytics:
        # Simulate network delay
        await asyncio.sleep(1.0)
        
        # Generate some randomized but somewhat realistic data
        views = random.randint(100, 10000)
        watch_time = views * random.uniform(1.0, 5.0) # total minutes
        avg_view = watch_time / views if views > 0 else 0
        retention = random.uniform(20.0, 75.0)
        ctr = random.uniform(1.5, 12.0)
        likes = int(views * random.uniform(0.01, 0.1))
        comments = int(likes * random.uniform(0.05, 0.3))
        shares = int(likes * random.uniform(0.01, 0.1))
        subs = int(views * random.uniform(0.001, 0.02))
        
        return ContentAnalytics(
            job_id=job_id,
            youtube_video_id=video_id,
            views=views,
            watch_time=watch_time,
            avg_view_duration=avg_view,
            retention=retention,
            ctr=ctr,
            likes=likes,
            comments=comments,
            shares=shares,
            subscriber_gain=subs
        )
