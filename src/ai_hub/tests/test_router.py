import pytest
from src.ai_hub.models import AIRequest
from src.ai_hub.registry import ModelRegistry
from src.ai_hub.capabilities import CapabilityCatalog
from src.ai_hub.pricing import PricingEngine
from src.ai_hub.quotas import QuotaManager
from src.ai_hub.governance import GovernanceEngine
from src.ai_hub.routing_policy import RoutingPolicy
from src.ai_hub.fallback import FallbackManager
from src.ai_hub.caching import ResponseCache
from src.ai_hub.router import RoutingEngine

@pytest.fixture
def hub_setup():
    registry = ModelRegistry()
    capabilities = CapabilityCatalog()
    pricing = PricingEngine()
    quotas = QuotaManager()
    governance = GovernanceEngine()
    policy = RoutingPolicy()
    fallback = FallbackManager(registry)
    cache = ResponseCache()
    
    router = RoutingEngine(
        registry, capabilities, pricing, quotas, governance, policy, fallback, cache
    )
    return router, quotas, cache

def test_successful_routing(hub_setup):
    router, _, _ = hub_setup
    
    req = AIRequest(
        tenant_id="tenant-1",
        task_type="generation",
        prompt="Write a hello world script",
        required_capabilities=["code"],
        preferred_model="gpt-3.5-turbo"
    )
    
    resp = router.route_request(req)
    assert resp is not None
    assert resp.model_used == "gpt-3.5-turbo"
    assert "Mocked OpenAI Response" in resp.content
    assert resp.is_cached is False

def test_governance_denial(hub_setup):
    router, _, _ = hub_setup
    
    # Tenant 1 has gpt-4 in deny list in GovernanceEngine defaults
    req = AIRequest(
        tenant_id="tenant-1",
        task_type="generation",
        prompt="Super secret prompt",
        preferred_model="gpt-4",
        required_capabilities=["function_calling"]
    )
    
    # It should fail because no other models support function_calling and gpt-4 is denied
    with pytest.raises(ValueError, match="No models available"):
        router.route_request(req)

def test_caching(hub_setup):
    router, _, _ = hub_setup
    
    req1 = AIRequest(
        tenant_id="tenant-1",
        task_type="generation",
        prompt="Tell me a joke.",
        preferred_model="gemini-pro"
    )
    resp1 = router.route_request(req1)
    assert resp1.is_cached is False
    
    req2 = AIRequest(
        tenant_id="tenant-1",
        task_type="generation",
        prompt="Tell me a joke.", # Exact same prompt and tenant
        preferred_model="gemini-pro"
    )
    resp2 = router.route_request(req2)
    assert resp2.is_cached is True
    assert resp2.latency_ms == 5.0 # Fast cache hit latency

def test_quota_fallback(hub_setup):
    router, quotas, _ = hub_setup
    
    # Exhaust budget for tenant-1
    quotas.quotas["tenant-1"].current_spend_usd = 99.998
    
    req = AIRequest(
        tenant_id="tenant-1",
        task_type="generation",
        prompt="Write an essay.",
        preferred_model="gemini-pro", # This will cost something, likely pushing over 100
        max_tokens=2000
    )
    
    resp = router.route_request(req)
    # Since gemini costs money, it should route to the free local model 'llama3'
    assert resp.model_used == "llama3"
    assert resp.estimated_cost_usd == 0.0
