import os

class DatabaseConfig:
    def __init__(self):
        self.db_path = os.environ.get("DATABASE_PATH", "cyberflow.db")
        self.backup_dir = os.environ.get("BACKUP_DIR", "backups")

config = DatabaseConfig()
