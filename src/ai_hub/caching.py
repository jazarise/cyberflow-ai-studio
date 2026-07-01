import hashlib
from typing import Dict, Optional
from src.ai_hub.models import AIRequest, AIResponse

class ResponseCache:
    """Caches model responses to reduce latency and cost for repeated requests."""
    
    def __init__(self):
        self._cache: Dict[str, AIResponse] = {}

    def _generate_key(self, request: AIRequest, model_id: str) -> str:
        # Simplistic hash of tenant + model + prompt
        key_str = f"{request.tenant_id}::{model_id}::{request.prompt}"
        return hashlib.sha256(key_str.encode("utf-8")).hexdigest()

    def get(self, request: AIRequest, model_id: str) -> Optional[AIResponse]:
        key = self._generate_key(request, model_id)
        cached = self._cache.get(key)
        if cached:
            # Create a clone but update request_id and is_cached flag
            cloned = cached.model_copy(deep=True)
            cloned.request_id = request.request_id
            cloned.is_cached = True
            cloned.latency_ms = 5.0 # Cache hit latency
            cloned.estimated_cost_usd = 0.0 # Free
            return cloned
        return None

    def put(self, request: AIRequest, model_id: str, response: AIResponse):
        key = self._generate_key(request, model_id)
        self._cache[key] = response
