import os
import shutil
import uuid
from datetime import datetime
from .models import BackupRecord
from .logging import setup_logger

logger = setup_logger(__name__)

class BackupManager:
    def __init__(self, data_dir: str = "data", backup_dir: str = "backups"):
        self.data_dir = data_dir
        self.backup_dir = backup_dir
        os.makedirs(self.backup_dir, exist_ok=True)
        
    def create_backup(self) -> BackupRecord:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_path = os.path.join(self.backup_dir, f"backup_{timestamp}")
        
        logger.info(f"Starting backup of {self.data_dir} to {zip_path}.zip")
        shutil.make_archive(zip_path, 'zip', self.data_dir)
        
        record = BackupRecord(
            id=str(uuid.uuid4()),
            timestamp=datetime.now().isoformat(),
            path=f"{zip_path}.zip",
            size_bytes=os.path.getsize(f"{zip_path}.zip"),
            status="completed"
        )
        logger.info("Backup completed successfully")
        return record
