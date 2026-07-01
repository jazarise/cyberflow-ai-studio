import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from src.workflow.config import config

class AnalyticsRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS video_metrics (
                    job_id TEXT PRIMARY KEY,
                    lesson_id TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    views INTEGER DEFAULT 0,
                    likes INTEGER DEFAULT 0,
                    comments INTEGER DEFAULT 0,
                    watch_time_seconds INTEGER DEFAULT 0,
                    retention_percentage REAL DEFAULT 0.0,
                    collected_at TEXT NOT NULL,
                    raw_data TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    instruction TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.commit()

    def save_metrics(self, job_id: str, lesson_id: str, platform: str, metrics: Dict[str, Any]):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                '''INSERT OR REPLACE INTO video_metrics 
                   (job_id, lesson_id, platform, views, likes, comments, watch_time_seconds, retention_percentage, collected_at, raw_data)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    job_id,
                    lesson_id,
                    platform,
                    metrics.get("views", 0),
                    metrics.get("likes", 0),
                    metrics.get("comments", 0),
                    metrics.get("watch_time_seconds", 0),
                    metrics.get("retention_percentage", 0.0),
                    datetime.utcnow().isoformat(),
                    json.dumps(metrics)
                )
            )
            conn.commit()
            
    def save_recommendation(self, job_id: str, category: str, instruction: str, confidence: float):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                '''INSERT INTO recommendations (job_id, category, instruction, confidence, created_at)
                   VALUES (?, ?, ?, ?, ?)''',
                (job_id, category, instruction, confidence, datetime.utcnow().isoformat())
            )
            conn.commit()
            
    def get_all_metrics(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM video_metrics")
            cols = [desc[0] for desc in cursor.description]
            return [dict(zip(cols, row)) for row in cursor.fetchall()]
            
    def get_all_recommendations(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM recommendations")
            cols = [desc[0] for desc in cursor.description]
            return [dict(zip(cols, row)) for row in cursor.fetchall()]
