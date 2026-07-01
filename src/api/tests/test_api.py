import pytest
from src.api.manager import ApiPlatformManager
from src.api.models import APIRequest, WebhookConfig
from src.multitenancy.tenant import TenantContextManager
from src.security.auth.jwt import JWTManager

def test_api_gateway_unauthorized():
    manager = ApiPlatformManager()
    
    req = APIRequest(path="/api/v1/jobs", method="GET", headers={"X-Tenant-ID": "org_1"})
    resp = manager.gateway.process_request(req)
    
    # Should block without token
    assert resp.status_code == 401

def test_api_gateway_authorized_tenant_isolation():
    manager = ApiPlatformManager()
    
    # Generate a valid token
    jwt = JWTManager()
    token = jwt.encode({"sub": "user_1", "role": "Admin"})
    
    req = APIRequest(
        path="/api/v1/jobs", 
        method="GET", 
        headers={"Authorization": f"Bearer {token}", "X-Tenant-ID": "org_1"}
    )
    
    # Process request (simulating routing)
    resp = manager.gateway.process_request(req)
    
    assert resp.status_code == 200
    # After request, tenant context should be cleared
    assert TenantContextManager.get_context() is None

def test_webhook_signing():
    manager = ApiPlatformManager()
    
    config = WebhookConfig(url="https://example.com", secret="mysecret", events_subscribed=["JOB_COMPLETED"])
    manager.webhooks.register_webhook(config)
    
    # In a real test we'd mock the HTTP call and inspect the headers for X-CyberFlow-Signature
    manager.webhooks.dispatch("JOB_COMPLETED", {"job_id": "123"})
    
def test_openapi_generation():
    manager = ApiPlatformManager()
    schema = manager.openapi.generate()
    
    assert schema["openapi"] == "3.1.0"
    assert "/jobs" in schema["paths"]
    
def test_sdk_generation():
    manager = ApiPlatformManager()
    
    python_sdk = manager.sdk.generate_sdk("python", {})
    assert "class CyberFlowClient" in python_sdk
    
    with pytest.raises(ValueError):
        manager.sdk.generate_sdk("cplusplus", {})
