from typing import List
from src.ai_hub.models import ModelMetadata

class CapabilityCatalog:
    def has_all_capabilities(self, model: ModelMetadata, required: List[str]) -> bool:
        """Returns True if the model possesses all required capabilities."""
        if not required:
            return True
        return all(cap in model.capabilities for cap in required)
