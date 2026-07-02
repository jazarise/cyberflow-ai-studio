import sqlite3
import uuid
import time
import os
import asyncio
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class ContentRender(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    output_path: str = ""
    thumbnail_path: str = ""
    duration: float = 0.0
    resolution: str = "1920x1080"
    fps: int = 30
    codec: str = "libx264"
    file_size: int = 0
    render_time: float = 0.0
    status: str = "RENDERING"
    youtube_video_id: Optional[str] = None
    youtube_url: Optional[str] = None
    upload_time: Optional[float] = None
    visibility: Optional[str] = None
    published_at: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class RenderRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_renders (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    output_path TEXT NOT NULL,
                    thumbnail_path TEXT NOT NULL,
                    duration REAL NOT NULL,
                    resolution TEXT NOT NULL,
                    fps INTEGER NOT NULL,
                    codec TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    render_time REAL NOT NULL,
                    status TEXT NOT NULL,
                    youtube_video_id TEXT,
                    youtube_url TEXT,
                    upload_time REAL,
                    visibility TEXT,
                    published_at TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def _row_to_render(self, row) -> ContentRender:
        return ContentRender(
            id=row[0], job_id=row[1], output_path=row[2], thumbnail_path=row[3],
            duration=row[4], resolution=row[5], fps=row[6], codec=row[7],
            file_size=row[8], render_time=row[9], status=row[10],
            youtube_video_id=row[11], youtube_url=row[12], upload_time=row[13],
            visibility=row[14], published_at=row[15],
            created_at=datetime.fromisoformat(row[16])
        )

    def save_render(self, render: ContentRender) -> ContentRender:
        with self._get_conn() as conn:
            conn.execute(
                '''INSERT OR REPLACE INTO content_renders 
                   (id, job_id, output_path, thumbnail_path, duration, resolution, fps, codec, file_size, render_time, status, youtube_video_id, youtube_url, upload_time, visibility, published_at, created_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    render.id, render.job_id, render.output_path, render.thumbnail_path,
                    render.duration, render.resolution, render.fps, render.codec,
                    render.file_size, render.render_time, render.status,
                    render.youtube_video_id, render.youtube_url, render.upload_time,
                    render.visibility, render.published_at, render.created_at.isoformat()
                )
            )
            conn.commit()
        return render

    def get_render_by_job(self, job_id: str) -> Optional[ContentRender]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_renders WHERE job_id = ? ORDER BY created_at DESC LIMIT 1', (job_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_render(row)
            return None


class MockVideoRenderer:
    """
    Simulates FFmpeg composition.
    """
    def __init__(self, base_output_dir: str = "./renders"):
        self.base_output_dir = base_output_dir
        os.makedirs(self.base_output_dir, exist_ok=True)

    async def render_video(self, job_id: str, progress_callback) -> ContentRender:
        start_time = time.time()
        job_dir = os.path.join(self.base_output_dir, job_id)
        os.makedirs(job_dir, exist_ok=True)
        
        output_path = os.path.join(job_dir, "final_video.mp4")
        thumbnail_path = os.path.join(job_dir, "thumbnail.png")
        
        # Simulate rendering loop
        for progress in range(0, 101, 20):
            await asyncio.sleep(0.5)
            if progress_callback:
                await progress_callback(progress)
                
        with open(output_path, "w") as f:
            f.write("Dummy MP4 Data")
        with open(thumbnail_path, "w") as f:
            f.write("Dummy PNG Data")
            
        render_time = time.time() - start_time
        
        return ContentRender(
            job_id=job_id,
            output_path=output_path,
            thumbnail_path=thumbnail_path,
            duration=180.0,
            file_size=os.path.getsize(output_path),
            render_time=render_time,
            status="VIDEO_READY"
        )


class MockYouTubePublisher:
    """
    Simulates YouTube Upload API.
    """
    async def publish(self, job_id: str, visibility: str = "Unlisted") -> dict:
        start = time.time()
        await asyncio.sleep(1.0) # simulate upload
        
        return {
            "youtube_video_id": f"dummy_id_{job_id[:8]}",
            "youtube_url": f"https://youtube.com/watch?v=dummy_id_{job_id[:8]}",
            "visibility": visibility,
            "upload_time": time.time() - start,
            "published_at": datetime.utcnow().isoformat()
        }
