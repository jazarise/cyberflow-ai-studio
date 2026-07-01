import logging
import datetime
import os
from .models import PublishStatus

logger = logging.getLogger(__name__)
AUDIT_LOG_FILE = "data/logs/publish_audit.log"

class PublishAudit:
    @staticmethod
    def log_publish(job_id: str, status: PublishStatus):
        os.makedirs(os.path.dirname(AUDIT_LOG_FILE), exist_ok=True)
        timestamp = datetime.datetime.now().isoformat()
        
        result = "SUCCESS" if status.success else "FAILED"
        msg = f"[{timestamp}] JOB:{job_id} PLATFORM:{status.platform} RESULT:{result} URL:{status.url} ERR:{status.error_message}\n"
        
        with open(AUDIT_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(msg)
            
        logger.info(msg.strip())
