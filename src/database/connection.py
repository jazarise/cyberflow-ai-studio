import sqlite3
import logging
from contextlib import contextmanager
from .config import config

logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection(db_path: str = None):
    """Context manager for SQLite database connection. Yields a cursor and commits on success."""
    path = db_path or config.db_path
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database transaction failed: {e}")
        raise
    finally:
        conn.close()
