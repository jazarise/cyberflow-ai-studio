from typing import Dict, Optional
from .models import SharedContext

class SharedContextManager:
    """In-memory key-value store acting as a secure collaborative whiteboard."""
    
    def __init__(self):
        self.store: Dict[str, SharedContext] = {}
        
    def create_context(self, context_id: str, tenant_id: str) -> SharedContext:
        ctx = SharedContext(context_id=context_id, tenant_id=tenant_id)
        self.store[context_id] = ctx
        return ctx
        
    def read_context(self, context_id: str, requestor_tenant: str) -> Optional[SharedContext]:
        ctx = self.store.get(context_id)
        if ctx and ctx.tenant_id == requestor_tenant:
            return ctx
        return None
        
    def update_context(self, context_id: str, requestor_tenant: str, key: str, value: any) -> bool:
        ctx = self.read_context(context_id, requestor_tenant)
        if not ctx:
            return False
            
        ctx.data[key] = value
        ctx.version += 1
        return True
