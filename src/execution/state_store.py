from typing import Optional
from .models import Checkpoint

class StateStore:
    """Interface for durable persistence (mocked in-memory dictionary)."""
    
    def __init__(self):
        self.store = {}
        
    def save_checkpoint(self, checkpoint: Checkpoint):
        # We explicitly simulate serialization to JSON to ensure it's serializable
        serialized_data = checkpoint.model_dump_json()
        self.store[checkpoint.checkpoint_id] = serialized_data
        
    def load_checkpoint(self, checkpoint_id: str) -> Optional[Checkpoint]:
        data = self.store.get(checkpoint_id)
        if data:
            return Checkpoint.model_validate_json(data)
        return None
