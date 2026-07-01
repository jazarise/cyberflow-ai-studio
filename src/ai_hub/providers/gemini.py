import time
from typing import List
from .base import BaseProvider
from src.ai_hub.models import AIRequest, AIResponse, ModelMetadata

class GeminiProvider(BaseProvider):
    def __init__(self):
        super().__init__("Google")
        self._models = [
            ModelMetadata(
                model_id="gemini-pro",
                provider="Google",
                capabilities=["text", "multimodal", "fast_reasoning"],
                context_limit=32000,
                cost_per_1k_prompt_tokens=0.01,
                cost_per_1k_completion_tokens=0.02,
                base_latency_ms=300.0
            )
        ]

    def get_supported_models(self) -> List[ModelMetadata]:
        return self._models

    def execute_request(self, model_id: str, request: AIRequest) -> AIResponse:
        # Mock API execution
        time.sleep(0.1)
        return AIResponse(
            request_id=request.request_id,
            model_used=model_id,
            provider_used=self.name,
            content=f"[Mocked Gemini Response from {model_id}] Response to: {request.prompt}",
            token_usage_prompt=15,
            token_usage_completion=30,
            latency_ms=250.0
        )
