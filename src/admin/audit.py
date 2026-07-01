import json
import os
import logging
from typing import List
from .models import AuditRecord
from .events import admin_events, AdminEvent, AdminEventType

logger = logging.getLogger(__name__)

class AuditLogger:
    def __init__(self, log_file: str = "data/storage/admin/audit.jsonl"):
        self.log_file = log_file
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    def log_action(self, user: str, action: str, resource: str, outcome: str):
        record = AuditRecord(
            user=user,
            action=action,
            resource=resource,
            outcome=outcome
        )
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record.model_dump()) + '\n')
            
        admin_events.emit(AdminEvent(
            event_type=AdminEventType.AUDIT_LOGGED,
            payload=record.model_dump()
        ))
        
        logger.info(f"AUDIT: {user} {action} {resource} -> {outcome}")

    def get_recent_logs(self, limit: int = 50) -> List[AuditRecord]:
        if not os.path.exists(self.log_file):
            return []
            
        records = []
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    records.append(AuditRecord(**json.loads(line)))
                    
        return records[-limit:]
