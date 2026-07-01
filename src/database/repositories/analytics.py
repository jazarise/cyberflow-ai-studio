from src.database.connection import get_db_connection
from src.database.models import AnalyticsMetrics

class AnalyticsRepository:
    @staticmethod
    def get_metrics() -> AnalyticsMetrics:
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT COUNT(DISTINCT lesson_id) FROM generated_content")
            total_videos_generated = cursor.fetchone()[0] or 0
            
            cursor = conn.execute("SELECT COUNT(*) FROM publishing_history WHERE upload_status = 'success'")
            total_published = cursor.fetchone()[0] or 0
            
            cursor = conn.execute("SELECT COUNT(*) FROM publishing_history")
            total_attempts = cursor.fetchone()[0] or 0
            
            success_rate = (total_published / total_attempts * 100) if total_attempts > 0 else 0.0
            
            cursor = conn.execute("SELECT upload_status, COUNT(*) FROM publishing_history GROUP BY upload_status")
            failure_counts = {row[0]: row[1] for row in cursor.fetchall() if row[0] != 'success'}
            
            return AnalyticsMetrics(
                total_videos_generated=total_videos_generated,
                total_published=total_published,
                success_rate=success_rate,
                failure_counts=failure_counts
            )
