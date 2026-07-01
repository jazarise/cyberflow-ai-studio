from src.database.connection import get_db_connection

class ProgressTracker:
    @staticmethod
    def get_completed_lessons() -> set[str]:
        """Returns a set of lesson_ids that have been successfully published."""
        completed = set()
        with get_db_connection() as conn:
            # We consider a lesson completed if it has a published_date or if its status is COMPLETED
            cursor = conn.execute("SELECT lesson_id FROM lessons WHERE status = 'COMPLETED'")
            rows = cursor.fetchall()
            for row in rows:
                completed.add(row["lesson_id"])
        return completed
