import logging
from typing import List
from src.ai_hub.models import AIRequest, AIResponse, ModelMetadata
from src.ai_hub.registry import ModelRegistry
from src.ai_hub.events import hub_events, HubEvent, HubEventType

logger = logging.getLogger(__name__)

class FallbackManager:
    """Executes requests with retry and fallback logic."""
    
    def __init__(self, registry: ModelRegistry):
        self.registry = registry

    def execute_with_fallback(self, request: AIRequest, ranked_models: List[ModelMetadata]) -> AIResponse:
        for attempt, model in enumerate(ranked_models):
            provider = self.registry.get_provider(model.provider)
            if not provider:
                continue
                
            try:
                if attempt > 0:
                    logger.warning(f"Attempting fallback to {model.model_id} for request {request.request_id}")
                    hub_events.emit(HubEvent(
                        event_type=HubEventType.FALLBACK_TRIGGERED,
                        request_id=request.request_id,
                        model=model.model_id
                    ))
                    
                response = provider.execute_request(model.model_id, request)
                if attempt > 0:
                    response.fallback_triggered = True
                return response
                
            except Exception as e:
                logger.error(f"Execution failed on {model.model_id}: {e}")
                hub_events.emit(HubEvent(
                    event_type=HubEventType.MODEL_UNAVAILABLE,
                    request_id=request.request_id,
                    model=model.model_id,
                    payload={"error": str(e)}
                ))
                
        raise RuntimeError(f"All models failed for request {request.request_id}")
