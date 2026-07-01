import os
import json
from datetime import datetime
from .models import Checkpoint
from .logging import setup_logger

logger = setup_logger(__name__)

class RecoveryManager:
    """Workflow Replay System"""
    
    def __init__(self, checkpoints_dir: str = "data/checkpoints"):
        self.checkpoints_dir = checkpoints_dir
        os.makedirs(self.checkpoints_dir, exist_ok=True)
        
    def save_checkpoint(self, job_id: str, state_name: str, payload: dict):
        checkpoint = Checkpoint(
            job_id=job_id,
            state_name=state_name,
            payload=payload,
            timestamp=datetime.now().isoformat()
        )
        
        filepath = os.path.join(self.checkpoints_dir, f"job_{job_id}.json")
        with open(filepath, 'w') as f:
            f.write(checkpoint.model_dump_json())
            
        logger.info(f"Saved checkpoint for job {job_id} at {state_name}")
        
    def load_checkpoint(self, job_id: str) -> Checkpoint:
        filepath = os.path.join(self.checkpoints_dir, f"job_{job_id}.json")
        if not os.path.exists(filepath):
            logger.warning(f"No checkpoint found for job {job_id}")
            return None
            
        with open(filepath, 'r') as f:
            data = json.load(f)
            return Checkpoint(**data)
