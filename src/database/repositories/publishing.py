from typing import List, Optional
from src.database.connection import get_db_connection
from src.database.models import PublishingHistoryModel

class PublishingRepository:
    @staticmethod
    def create(record: PublishingHistoryModel):
        with get_db_connection() as conn:
            conn.execute(
                '''INSERT INTO publishing_history 
                   (lesson_id, platform, upload_status, publish_time, video_url, response_code, error_message, retry_count) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (record.lesson_id, record.platform, record.upload_status, record.publish_time, 
                 record.video_url, record.response_code, record.error_message, record.retry_count)
            )

    @staticmethod
    def get_by_lesson_id(lesson_id: str) -> List[PublishingHistoryModel]:
        with get_db_connection() as conn:
            cursor = conn.execute('SELECT * FROM publishing_history WHERE lesson_id = ?', (lesson_id,))
            rows = cursor.fetchall()
            return [PublishingHistoryModel(**dict(row)) for row in rows]
