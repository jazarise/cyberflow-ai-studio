import time
from typing import List
from .base import BaseProvider
from src.ai_hub.models import AIRequest, AIResponse, ModelMetadata

class OllamaProvider(BaseProvider):
    def __init__(self):
        super().__init__("Ollama")
        self._models = [
            ModelMetadata(
                model_id="llama3",
                provider="Ollama",
                capabilities=["text", "offline", "private_deployment"],
                context_limit=8192,
                cost_per_1k_prompt_tokens=0.0,
                cost_per_1k_completion_tokens=0.0,
                base_latency_ms=600.0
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
            content=f"[Mocked Ollama Response from {model_id}] Response to: {request.prompt}",
            token_usage_prompt=20,
            token_usage_completion=40,
            latency_ms=500.0
        )
