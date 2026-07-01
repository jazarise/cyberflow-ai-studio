import time
import logging
from .events import admin_events, AdminEvent, AdminEventType

logger = logging.getLogger(__name__)

class BackupManager:
    def __init__(self):
        self.last_backup_time = None
        self.last_backup_status = "No backup taken yet"

    def execute_backup(self) -> bool:
        """Simulates taking a snapshot of DB and Assets."""
        logger.info("Starting system backup...")
        
        try:
            # Mock delay for zipping DB/Assets
            time.sleep(0.5) 
            
            self.last_backup_time = time.time()
            self.last_backup_status = "Success"
            
            admin_events.emit(AdminEvent(
                event_type=AdminEventType.BACKUP_COMPLETED,
                payload={"size_mb": 145.2, "duration_seconds": 0.5}
            ))
            logger.info("Backup completed successfully.")
            return True
        except Exception as e:
            self.last_backup_status = f"Failed: {str(e)}"
            admin_events.emit(AdminEvent(
                event_type=AdminEventType.BACKUP_FAILED,
                payload={"error": str(e)}
            ))
            logger.error(f"Backup failed: {e}")
            return False
            
    def get_status(self) -> dict:
        return {
            "last_backup_time": self.last_backup_time,
            "status": self.last_backup_status
        }
