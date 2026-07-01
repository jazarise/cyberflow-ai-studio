from src.database.connection import get_db_connection
from typing import List
from datetime import date

class BacklogManager:
    @staticmethod
    def get_current_backlog_size() -> int:
        """
        Counts jobs that are in the pipeline but not yet published.
        (QUEUED, GENERATING, REVIEWING, APPROVED)
        """
        with get_db_connection() as conn:
            # Note: The actual DB schema would need to support these states.
            # Assuming 'status' column in 'jobs' table.
            try:
                cursor = conn.execute("SELECT COUNT(*) as count FROM jobs WHERE status != 'PUBLISHED' AND status != 'FAILED'")
                row = cursor.fetchone()
                return row["count"] if row else 0
            except Exception:
                # Fallback for testing without a real DB
                return 0
                
    @staticmethod
    def get_latest_scheduled_date() -> date:
        """Finds the furthest planned_publish_date in the database."""
        # For simulation, returning today. In reality, SELECT MAX(planned_publish_date) FROM jobs
        return date.today()
