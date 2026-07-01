import pytest
from src.multitenancy.manager import MultiTenantManager
from src.multitenancy.models import PlanType, TenantContext
from src.multitenancy.tenant import TenantContextManager
from src.multitenancy.quotas import QuotaExceededException
from src.multitenancy.isolation import IsolationManager, IsolationViolationException

def test_tenant_onboarding():
    manager = MultiTenantManager()
    
    org = manager.onboard_tenant("RedTeam Journey", "redteam", PlanType.PRO)
    
    assert org.org_id == "org_redteam"
    assert org.plan == PlanType.PRO
    assert org.name == "RedTeam Journey"
    
def test_quota_enforcement():
    manager = MultiTenantManager()
    
    # Starter plan has max 100 AI jobs
    org = manager.onboard_tenant("Small Biz", "smallbiz", PlanType.STARTER)
    org.usage.ai_jobs = 99
    
    # 100th job should succeed
    manager.quotas.increment_ai_jobs(org)
    
    # 101st job should fail
    with pytest.raises(QuotaExceededException):
        manager.quotas.increment_ai_jobs(org)
        
def test_tenant_context_and_isolation():
    manager = MultiTenantManager()
    
    # 1. Setup two contexts
    ctx1 = TenantContext(tenant_id="org_alpha")
    ctx2 = TenantContext(tenant_id="org_beta")
    
    # 2. Simulate Request 1 (Alpha)
    token = TenantContextManager.set_context(ctx1)
    
    # Should be able to access own data
    IsolationManager.enforce_isolation("org_alpha", "workflow")
    
    # Should NOT be able to access Beta's data
    with pytest.raises(IsolationViolationException):
        IsolationManager.enforce_isolation("org_beta", "workflow")
        
    TenantContextManager.clear_context(token)
    
    # 3. If no context is set, attempting to get it should raise
    with pytest.raises(RuntimeError):
        TenantContextManager.get_tenant_id()
