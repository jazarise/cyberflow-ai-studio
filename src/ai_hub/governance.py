from typing import List
from src.ai_hub.models import ModelMetadata

class GovernanceEngine:
    """Enforces tenant-specific allow/deny lists and compliance policies."""
    
    def __init__(self):
        # tenant_id -> list of allowed models
        self.allow_lists = {
            "tenant-1": ["gpt-3.5-turbo", "gemini-pro", "llama3"]
        }
        self.deny_lists = {
            "tenant-1": ["gpt-4"] # Maybe it's too expensive
        }

    def is_model_allowed(self, tenant_id: str, model: ModelMetadata) -> bool:
        if tenant_id in self.deny_lists and model.model_id in self.deny_lists[tenant_id]:
            return False
            
        if tenant_id in self.allow_lists:
            return model.model_id in self.allow_lists[tenant_id]
            
        return True
