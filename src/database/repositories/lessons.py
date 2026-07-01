from typing import Optional, List
from src.database.connection import get_db_connection
from src.database.models import LessonModel

class LessonsRepository:
    @staticmethod
    def create(lesson: LessonModel):
        with get_db_connection() as conn:
            conn.execute(
                '''INSERT INTO lessons (lesson_id, topic, category, difficulty, curriculum_position, status) 
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (lesson.lesson_id, lesson.topic, lesson.category, lesson.difficulty, lesson.curriculum_position, lesson.status)
            )

    @staticmethod
    def get(lesson_id: str) -> Optional[LessonModel]:
        with get_db_connection() as conn:
            cursor = conn.execute('SELECT * FROM lessons WHERE lesson_id = ?', (lesson_id,))
            row = cursor.fetchone()
            if row:
                return LessonModel(**dict(row))
        return None
