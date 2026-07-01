import logging
import datetime
import os

logger = logging.getLogger(__name__)
AUDIT_LOG_FILE = "data/logs/telegram_audit.log"

class AuditLogger:
    @staticmethod
    def log_action(user_id: int, username: str, action: str, job_id: str):
        os.makedirs(os.path.dirname(AUDIT_LOG_FILE), exist_ok=True)
        timestamp = datetime.datetime.now().isoformat()
        
        log_entry = f"[{timestamp}] USER:{user_id} ({username}) ACTION:{action} JOB:{job_id}\n"
        
        with open(AUDIT_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_entry)
            
        logger.info(log_entry.strip())
