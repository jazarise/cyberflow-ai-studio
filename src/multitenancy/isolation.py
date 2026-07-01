import logging
from typing import Any, Dict
from .tenant import TenantContextManager
from .events import tenant_events, TenantEvent, TenantEventType

logger = logging.getLogger(__name__)

class IsolationViolationException(Exception):
    pass

class IsolationManager:
    """
    Middleware simulating Database Isolation.
    Every data query must pass through here to ensure the resource's owner matches the active Tenant Context.
    """
    
    @staticmethod
    def enforce_isolation(resource_tenant_id: str, resource_type: str = "generic"):
        """Validates that the current thread's tenant context matches the resource."""
        current_tenant = TenantContextManager.get_tenant_id()
        
        if current_tenant != resource_tenant_id:
            logger.critical(
                f"ISOLATION VIOLATION: Tenant {current_tenant} attempted to access {resource_type} belonging to {resource_tenant_id}"
            )
            
            tenant_events.emit(TenantEvent(
                event_type=TenantEventType.ISOLATION_VIOLATION,
                tenant_id=current_tenant,
                payload={"target_tenant": resource_tenant_id, "resource_type": resource_type}
            ))
            
            raise IsolationViolationException("CRITICAL: Cross-tenant data access blocked.")
            
        logger.debug(f"Isolation check passed for {resource_type}.")
