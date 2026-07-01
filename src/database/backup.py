import sqlite3
import os
import logging
from datetime import datetime
from .config import config

logger = logging.getLogger(__name__)

class DatabaseBackup:
    @staticmethod
    def create_backup(db_path: str = None, backup_dir: str = None) -> str:
        db_path = db_path or config.db_path
        backup_dir = backup_dir or config.backup_dir
        
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(backup_dir, f"cyberflow_backup_{timestamp}.db")
        
        try:
            # SQLite online backup API is safe and doesn't require locking the main db exclusively
            with sqlite3.connect(db_path) as source:
                with sqlite3.connect(backup_file) as target:
                    source.backup(target)
            logger.info(f"Successfully created database backup at {backup_file}")
            return backup_file
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            raise
