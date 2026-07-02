import sqlite3
import json
import uuid
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class ContentScene(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    scene_number: int
    scene_title: str
    scene_duration: str
    narration: str
    visual_prompt: str
    animation_notes: str
    b_roll_notes: str
    text_overlay: str
    keywords: List[str]
    transition: str
    music_style: str
    sound_effects: str
    estimated_duration: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ScenePlanCreate(BaseModel):
    scene_number: int
    scene_title: str
    scene_duration: str
    narration: str
    visual_prompt: str
    animation_notes: str
    b_roll_notes: str
    text_overlay: str
    keywords: List[str]
    transition: str
    music_style: str
    sound_effects: str
    estimated_duration: str

class BlueprintRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS content_scenes (
                    id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL,
                    scene_number INTEGER NOT NULL,
                    scene_title TEXT NOT NULL,
                    scene_duration TEXT NOT NULL,
                    narration TEXT NOT NULL,
                    visual_prompt TEXT NOT NULL,
                    animation_notes TEXT NOT NULL,
                    b_roll_notes TEXT NOT NULL,
                    text_overlay TEXT NOT NULL,
                    keywords TEXT NOT NULL,
                    transition TEXT NOT NULL,
                    music_style TEXT NOT NULL,
                    sound_effects TEXT NOT NULL,
                    estimated_duration TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def _row_to_scene(self, row) -> ContentScene:
        return ContentScene(
            id=row[0], job_id=row[1], scene_number=row[2], scene_title=row[3],
            scene_duration=row[4], narration=row[5], visual_prompt=row[6],
            animation_notes=row[7], b_roll_notes=row[8], text_overlay=row[9],
            keywords=json.loads(row[10]) if row[10] else [], transition=row[11],
            music_style=row[12], sound_effects=row[13], estimated_duration=row[14],
            created_at=datetime.fromisoformat(row[15])
        )

    def save_blueprint(self, job_id: str, scenes: List[ScenePlanCreate]) -> List[ContentScene]:
        saved_scenes = []
        with self._get_conn() as conn:
            # Clear existing blueprint if regenerating
            conn.execute('DELETE FROM content_scenes WHERE job_id = ?', (job_id,))
            
            for scene_data in scenes:
                scene = ContentScene(
                    job_id=job_id,
                    scene_number=scene_data.scene_number,
                    scene_title=scene_data.scene_title,
                    scene_duration=scene_data.scene_duration,
                    narration=scene_data.narration,
                    visual_prompt=scene_data.visual_prompt,
                    animation_notes=scene_data.animation_notes,
                    b_roll_notes=scene_data.b_roll_notes,
                    text_overlay=scene_data.text_overlay,
                    keywords=scene_data.keywords,
                    transition=scene_data.transition,
                    music_style=scene_data.music_style,
                    sound_effects=scene_data.sound_effects,
                    estimated_duration=scene_data.estimated_duration
                )
                conn.execute(
                    '''INSERT INTO content_scenes 
                       (id, job_id, scene_number, scene_title, scene_duration, narration, visual_prompt,
                        animation_notes, b_roll_notes, text_overlay, keywords, transition, music_style, 
                        sound_effects, estimated_duration, created_at) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (
                        scene.id, scene.job_id, scene.scene_number, scene.scene_title, scene.scene_duration,
                        scene.narration, scene.visual_prompt, scene.animation_notes, scene.b_roll_notes,
                        scene.text_overlay, json.dumps(scene.keywords), scene.transition, scene.music_style,
                        scene.sound_effects, scene.estimated_duration, scene.created_at.isoformat()
                    )
                )
                saved_scenes.append(scene)
            conn.commit()
        return saved_scenes

    def get_blueprint(self, job_id: str) -> List[ContentScene]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM content_scenes WHERE job_id = ? ORDER BY scene_number ASC', (job_id,))
            rows = cursor.fetchall()
            return [self._row_to_scene(row) for row in rows]

    def update_scene(self, scene_id: str, data: dict):
        with self._get_conn() as conn:
            fields = []
            values = []
            for k, v in data.items():
                if k in ['id', 'job_id', 'created_at']: continue
                fields.append(f"{k} = ?")
                if k == 'keywords' and isinstance(v, list):
                    values.append(json.dumps(v))
                else:
                    values.append(v)
            if not fields: return
            
            values.append(scene_id)
            query = f"UPDATE content_scenes SET {', '.join(fields)} WHERE id = ?"
            conn.execute(query, tuple(values))
            conn.commit()

    def delete_scene(self, scene_id: str):
        with self._get_conn() as conn:
            conn.execute('DELETE FROM content_scenes WHERE id = ?', (scene_id,))
            conn.commit()
