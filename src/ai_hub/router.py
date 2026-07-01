import logging
from typing import List, Optional
from src.ai_hub.models import AIRequest, AIResponse, RouteDecision
from src.ai_hub.events import hub_events, HubEvent, HubEventType
from src.ai_hub.registry import ModelRegistry
from src.ai_hub.capabilities import CapabilityCatalog
from src.ai_hub.pricing import PricingEngine
from src.ai_hub.quotas import QuotaManager
from src.ai_hub.governance import GovernanceEngine
from src.ai_hub.routing_policy import RoutingPolicy
from src.ai_hub.fallback import FallbackManager
from src.ai_hub.caching import ResponseCache

logger = logging.getLogger(__name__)

class RoutingEngine:
    """Central entry point for all AI inference requests."""
    
    def __init__(self, 
                 registry: ModelRegistry,
                 capabilities: CapabilityCatalog,
                 pricing: PricingEngine,
                 quotas: QuotaManager,
                 governance: GovernanceEngine,
                 policy: RoutingPolicy,
                 fallback: FallbackManager,
                 cache: ResponseCache):
        self.registry = registry
        self.capabilities = capabilities
        self.pricing = pricing
        self.quotas = quotas
        self.governance = governance
        self.policy = policy
        self.fallback = fallback
        self.cache = cache

    def route_request(self, request: AIRequest) -> AIResponse:
        logger.info(f"Received AIRequest {request.request_id} for tenant {request.tenant_id}")
        
        hub_events.emit(HubEvent(
            event_type=HubEventType.MODEL_REQUEST_RECEIVED,
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            payload={"task_type": request.task_type}
        ))
        
        # 1. Filter by Governance & Capabilities
        candidates = []
        for model in self.registry.get_all_models():
            if not self.governance.is_model_allowed(request.tenant_id, model):
                continue
            if not self.capabilities.has_all_capabilities(model, request.required_capabilities):
                continue
            if model.context_limit < request.max_tokens:
                continue
            candidates.append(model)
            
        if not candidates:
            error_msg = "No models available satisfying governance, capabilities, and context limits."
            logger.error(error_msg)
            hub_events.emit(HubEvent(
                event_type=HubEventType.ROUTING_FAILED,
                request_id=request.request_id,
                tenant_id=request.tenant_id,
                payload={"reason": error_msg}
            ))
            raise ValueError(error_msg)
            
        # 2. Score & Rank Models
        ranked_models = self.policy.score_models(request, candidates)
        
        # 3. Budget Check & Selection
        affordable_models = []
        for model in ranked_models:
            cost = self.pricing.estimate_cost(model, len(request.prompt), request.max_tokens)
            if self.quotas.can_afford(request.tenant_id, cost):
                affordable_models.append((model, cost))
                
        if not affordable_models:
            hub_events.emit(HubEvent(
                event_type=HubEventType.BUDGET_EXCEEDED,
                request_id=request.request_id,
                tenant_id=request.tenant_id
            ))
            raise ValueError("Tenant budget exceeded for all viable models.")
            
        selected_model, estimated_cost = affordable_models[0]
            
        hub_events.emit(HubEvent(
            event_type=HubEventType.MODEL_SELECTED,
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            model=selected_model.model_id,
            estimated_cost=estimated_cost
        ))
        
        # 4. Check Cache
        cached_response = self.cache.get(request, selected_model.model_id)
        if cached_response:
             logger.info(f"Cache hit for request {request.request_id}")
             self._record_success(request, cached_response)
             return cached_response
             
        # 5. Execute with Fallback
        response = self.fallback.execute_with_fallback(request, [m for m, _ in affordable_models])
        
        # Update cost based on actual usage
        actual_cost = self.pricing.estimate_cost(selected_model, len(request.prompt), response.token_usage_completion)
        response.estimated_cost_usd = actual_cost
        
        # 6. Record and Cache
        self.cache.put(request, selected_model.model_id, response)
        self.quotas.record_spend(request.tenant_id, actual_cost)
        self._record_success(request, response)
        
        return response

    def _record_success(self, request: AIRequest, response: AIResponse):
        hub_events.emit(HubEvent(
            event_type=HubEventType.REQUEST_EXECUTED,
            request_id=request.request_id,
            tenant_id=request.tenant_id,
            model=response.model_used,
            latency=response.latency_ms,
            token_usage=response.token_usage_prompt + response.token_usage_completion,
            estimated_cost=response.estimated_cost_usd
        ))
