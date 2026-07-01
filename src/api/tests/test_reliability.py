import pytest
from src.api.manager import ApiPlatformManager
from src.api.rate_limit import RateLimitExceeded
from src.api.pagination import Paginator

def test_rate_limiter():
    manager = ApiPlatformManager()
    tenant = "tenant_A"
    
    # 5 requests should pass
    for _ in range(5):
        manager.rate_limiter.check_and_consume(tenant, limit=5)
        
    # 6th request should fail
    with pytest.raises(RateLimitExceeded):
        manager.rate_limiter.check_and_consume(tenant, limit=5)

def test_idempotency():
    manager = ApiPlatformManager()
    
    # First request
    key = "idem_123"
    assert manager.idempotency.check_key(key) is None
    manager.idempotency.store_key(key, {"status": "created", "id": "obj_1"})
    
    # Second request (duplicate)
    cached_payload = manager.idempotency.check_key(key)
    assert cached_payload is not None
    assert cached_payload["id"] == "obj_1"

def test_pagination():
    items = list(range(100)) # 0 to 99
    
    page = Paginator.paginate(items, offset=10, limit=5)
    
    assert len(page["data"]) == 5
    assert page["data"] == [10, 11, 12, 13, 14]
    assert page["meta"]["total"] == 100
    assert page["meta"]["has_more"] is True

def test_integrations():
    manager = ApiPlatformManager()
    tenant = "tenant_X"
    
    # Check marketplace
    available = manager.marketplace.list_available()
    assert len(available) > 0
    slack = next((i for i in available if i.id == "slack"), None)
    assert slack is not None
    
    # Install slack
    success = manager.integrations.install(tenant, "slack")
    assert success is True
    
    # Verify installed
    installed = manager.integrations.get_installed(tenant)
    assert "slack" in installed
    
    # Try invalid
    success_invalid = manager.integrations.install(tenant, "invalid_app")
    assert success_invalid is False
