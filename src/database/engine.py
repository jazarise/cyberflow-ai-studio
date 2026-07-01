import logging
from .migrations.runner import MigrationRunner
from .config import config

logger = logging.getLogger(__name__)

class DatabaseEngine:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.db_path
        
    def initialize(self):
        logger.info("Initializing DatabaseEngine...")
        MigrationRunner.run_migrations(self.db_path)
