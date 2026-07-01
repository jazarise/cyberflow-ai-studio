from src.database.connection import get_db_connection
from src.database.models import ContentModel
from datetime import datetime, timezone

class ContentRepository:
    @staticmethod
    def create(content: ContentModel):
        if not content.created_at:
            content.created_at = datetime.now(timezone.utc).isoformat()
            
        with get_db_connection() as conn:
            conn.execute(
                '''INSERT INTO generated_content 
                   (lesson_id, script, storyboard, subtitle_file, metadata, thumbnail_path, video_path, prompt_version, created_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (content.lesson_id, content.script, content.storyboard, content.subtitle_file, 
                 content.metadata, content.thumbnail_path, content.video_path, content.prompt_version, content.created_at)
            )
