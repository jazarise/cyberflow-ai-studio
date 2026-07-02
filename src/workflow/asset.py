import sqlite3
import uuid
import time
import os
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config
from src.workflow.blueprint import ContentScene

class ContentAsset(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    scene_number: int
    asset_type: str # 'voice', 'image', 'diagram', 'subtitle'
    provider: str # 'mock', 'elevenlabs', 'imagen', etc
    file_path: str
    file_size: int
    status: str # 'READY', 'FAILED', 'GENERATING'
    generation_time: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AssetRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_assets (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    scene_number INTEGER NOT NULL,
                    asset_type TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    generation_time REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def _row_to_asset(self, row) -> ContentAsset:
        return ContentAsset(
            id=row[0], job_id=row[1], scene_number=row[2], asset_type=row[3],
            provider=row[4], file_path=row[5], file_size=row[6], status=row[7],
            generation_time=row[8], created_at=datetime.fromisoformat(row[9])
        )

    def save_asset(self, asset: ContentAsset) -> ContentAsset:
        with self._get_conn() as conn:
            conn.execute(
                '''INSERT OR REPLACE INTO content_assets 
                   (id, job_id, scene_number, asset_type, provider, file_path, file_size, status, generation_time, created_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    asset.id, asset.job_id, asset.scene_number, asset.asset_type,
                    asset.provider, asset.file_path, asset.file_size, asset.status,
                    asset.generation_time, asset.created_at.isoformat()
                )
            )
            conn.commit()
        return asset

    def get_assets_by_job(self, job_id: str) -> List[ContentAsset]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_assets WHERE job_id = ? ORDER BY scene_number ASC, asset_type ASC', (job_id,))
            rows = cursor.fetchall()
            return [self._row_to_asset(row) for row in rows]

    def clear_assets(self, job_id: str):
        with self._get_conn() as conn:
            conn.execute('DELETE FROM content_assets WHERE job_id = ?', (job_id,))
            conn.commit()


class MockAssetProvider:
    """
    Simulates external API calls (e.g., to ElevenLabs or Midjourney) 
    by creating dummy files and simulating latency.
    """
    def __init__(self, base_output_dir: str = "./assets"):
        self.base_output_dir = base_output_dir
        os.makedirs(self.base_output_dir, exist_ok=True)

    def generate_voice(self, scene: ContentScene) -> ContentAsset:
        start = time.time()
        # Simulate network/generation latency
        time.sleep(0.5) 
        
        # Create a dummy file
        job_dir = os.path.join(self.base_output_dir, scene.job_id)
        os.makedirs(job_dir, exist_ok=True)
        file_path = os.path.join(job_dir, f"scene_{scene.scene_number}_voice.wav")
        
        with open(file_path, "w") as f:
            f.write(f"Dummy Audio Data for: {scene.narration}")
            
        file_size = os.path.getsize(file_path)
        gen_time = time.time() - start
        
        return ContentAsset(
            job_id=scene.job_id,
            scene_number=scene.scene_number,
            asset_type="voice",
            provider="mock-tts",
            file_path=file_path,
            file_size=file_size,
            status="READY",
            generation_time=gen_time
        )

    def generate_image(self, scene: ContentScene) -> ContentAsset:
        start = time.time()
        time.sleep(0.8)
        
        job_dir = os.path.join(self.base_output_dir, scene.job_id)
        os.makedirs(job_dir, exist_ok=True)
        file_path = os.path.join(job_dir, f"scene_{scene.scene_number}_image.png")
        
        with open(file_path, "w") as f:
            f.write(f"Dummy Image Data for: {scene.visual_prompt}")
            
        file_size = os.path.getsize(file_path)
        gen_time = time.time() - start
        
        return ContentAsset(
            job_id=scene.job_id,
            scene_number=scene.scene_number,
            asset_type="image",
            provider="mock-image",
            file_path=file_path,
            file_size=file_size,
            status="READY",
            generation_time=gen_time
        )

    def generate_subtitles(self, scene: ContentScene) -> ContentAsset:
        start = time.time()
        time.sleep(0.2)
        
        job_dir = os.path.join(self.base_output_dir, scene.job_id)
        os.makedirs(job_dir, exist_ok=True)
        file_path = os.path.join(job_dir, f"scene_{scene.scene_number}_subs.srt")
        
        with open(file_path, "w") as f:
            f.write(f"1\n00:00:00,000 --> 00:00:05,000\n{scene.narration}")
            
        file_size = os.path.getsize(file_path)
        gen_time = time.time() - start
        
        return ContentAsset(
            job_id=scene.job_id,
            scene_number=scene.scene_number,
            asset_type="subtitle",
            provider="mock-subs",
            file_path=file_path,
            file_size=file_size,
            status="READY",
            generation_time=gen_time
        )
