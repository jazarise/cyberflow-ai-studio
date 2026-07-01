import os
import glob
import logging
from datetime import datetime, timezone
from src.database.connection import get_db_connection

logger = logging.getLogger(__name__)

class MigrationRunner:
    @staticmethod
    def run_migrations(db_path: str = None):
        """Scans for .sql files and executes them if not already applied."""
        logger.info("Running database migrations...")
        migration_dir = os.path.dirname(__file__)
        sql_files = sorted(glob.glob(os.path.join(migration_dir, "*.sql")))
        
        with get_db_connection(db_path) as conn:
            # Ensure migration table exists
            conn.execute('''
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL
                );
            ''')
            
            for file_path in sql_files:
                filename = os.path.basename(file_path)
                try:
                    version = int(filename.split('_')[0])
                except ValueError:
                    continue
                    
                cursor = conn.execute("SELECT 1 FROM schema_migrations WHERE version = ?", (version,))
                if cursor.fetchone() is None:
                    logger.info(f"Applying migration: {filename}")
                    with open(file_path, 'r') as f:
                        sql_script = f.read()
                    conn.executescript(sql_script)
                    conn.execute("INSERT INTO schema_migrations (version, applied_at) VALUES (?, ?)", 
                                 (version, datetime.now(timezone.utc).isoformat()))
