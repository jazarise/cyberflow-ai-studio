import os
import json
import logging
from datetime import datetime
import uuid
from .models import AuditLogEntry

logger = logging.getLogger(__name__)

class AuditLogger:
    def __init__(self, base_dir: str = "data/workspaces"):
        self.base_dir = base_dir
        
    def log(self, workspace_id: str, user_id: str, action: str, target_id: str, previous_state: str = None, new_state: str = None):
        ws_dir = os.path.join(self.base_dir, workspace_id)
        os.makedirs(ws_dir, exist_ok=True)
        log_file = os.path.join(ws_dir, "audit.jsonl")
        
        entry = AuditLogEntry(
            id=str(uuid.uuid4()),
            workspace_id=workspace_id,
            user_id=user_id,
            action=action,
            target_id=target_id,
            timestamp=str(datetime.now()),
            previous_state=previous_state,
            new_state=new_state
        )
        
        with open(log_file, "a") as f:
            f.write(entry.model_dump_json() + "\n")
            
        logger.debug(f"Audit log: {action} on {target_id} by {user_id}")
