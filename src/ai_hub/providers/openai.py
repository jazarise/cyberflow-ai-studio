import time
from typing import List
from .base import BaseProvider
from src.ai_hub.models import AIRequest, AIResponse, ModelMetadata

class OpenAIProvider(BaseProvider):
    def __init__(self):
        super().__init__("OpenAI")
        self._models = [
            ModelMetadata(
                model_id="gpt-4",
                provider="OpenAI",
                capabilities=["text", "code", "function_calling"],
                context_limit=8192,
                cost_per_1k_prompt_tokens=0.03,
                cost_per_1k_completion_tokens=0.06
            ),
            ModelMetadata(
                model_id="gpt-3.5-turbo",
                provider="OpenAI",
                capabilities=["text", "code"],
                context_limit=4096,
                cost_per_1k_prompt_tokens=0.0015,
                cost_per_1k_completion_tokens=0.002,
                base_latency_ms=200.0
            )
        ]

    def get_supported_models(self) -> List[ModelMetadata]:
        return self._models

    def execute_request(self, model_id: str, request: AIRequest) -> AIResponse:
        # Mock API execution
        time.sleep(0.1) # Simulate latency
        return AIResponse(
            request_id=request.request_id,
            model_used=model_id,
            provider_used=self.name,
            content=f"[Mocked OpenAI Response from {model_id}] Response to: {request.prompt}",
            token_usage_prompt=10,
            token_usage_completion=20,
            latency_ms=150.0
        )
