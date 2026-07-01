from typing import Dict
from src.ai_hub.models import Quota

class QuotaManager:
    """Manages tenant budgets for AI requests."""
    
    def __init__(self):
        self.quotas: Dict[str, Quota] = {}
        # Mock default quotas
        self.quotas["tenant-1"] = Quota(tenant_id="tenant-1", monthly_budget_usd=100.0)

    def can_afford(self, tenant_id: str, estimated_cost: float) -> bool:
        if tenant_id not in self.quotas:
            return True # No quota applied
            
        quota = self.quotas[tenant_id]
        return (quota.current_spend_usd + estimated_cost) <= quota.monthly_budget_usd

    def record_spend(self, tenant_id: str, actual_cost: float):
        if tenant_id in self.quotas:
            self.quotas[tenant_id].current_spend_usd += actual_cost
