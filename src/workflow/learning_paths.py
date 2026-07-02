import sqlite3
import uuid
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class LearningPathNode(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    path_id: str
    job_id: str
    order_index: int
    
class LearningPath(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    nodes: List[LearningPathNode] = []

class LearningPathRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS learning_paths (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS learning_path_nodes (
                    id TEXT PRIMARY KEY,
                    path_id TEXT NOT NULL,
                    job_id TEXT NOT NULL,
                    order_index INTEGER NOT NULL,
                    FOREIGN KEY(path_id) REFERENCES learning_paths(id),
                    FOREIGN KEY(job_id) REFERENCES content_jobs(id)
                )
            ''')
            conn.commit()

    def create_path(self, title: str, description: str) -> LearningPath:
        path = LearningPath(title=title, description=description)
        with self._get_conn() as conn:
            conn.execute(
                'INSERT INTO learning_paths (id, title, description, created_at) VALUES (?, ?, ?, ?)',
                (path.id, path.title, path.description, path.created_at.isoformat())
            )
            conn.commit()
        return path

    def add_node_to_path(self, path_id: str, job_id: str, order_index: int) -> LearningPathNode:
        node = LearningPathNode(path_id=path_id, job_id=job_id, order_index=order_index)
        with self._get_conn() as conn:
            conn.execute(
                'INSERT INTO learning_path_nodes (id, path_id, job_id, order_index) VALUES (?, ?, ?, ?)',
                (node.id, node.path_id, node.job_id, node.order_index)
            )
            conn.commit()
        return node
        
    def get_all_paths(self) -> List[LearningPath]:
        paths = []
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT id, title, description, created_at FROM learning_paths ORDER BY created_at ASC')
            for row in cursor.fetchall():
                path = LearningPath(
                    id=row[0], title=row[1], description=row[2], 
                    created_at=datetime.fromisoformat(row[3])
                )
                
                node_cursor = conn.execute('SELECT id, path_id, job_id, order_index FROM learning_path_nodes WHERE path_id = ? ORDER BY order_index ASC', (path.id,))
                path.nodes = [
                    LearningPathNode(id=n[0], path_id=n[1], job_id=n[2], order_index=n[3])
                    for n in node_cursor.fetchall()
                ]
                paths.append(path)
        return paths
