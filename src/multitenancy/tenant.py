import contextvars
import logging
from typing import Optional
from .models import TenantContext

logger = logging.getLogger(__name__)

# The core mechanism for tenant isolation: a thread-safe context variable
_tenant_context: contextvars.ContextVar[Optional[TenantContext]] = contextvars.ContextVar(
    "tenant_context", default=None
)

class TenantContextManager:
    @staticmethod
    def set_context(context: TenantContext) -> contextvars.Token:
        """Injects the tenant context into the current execution thread/async task."""
        logger.debug(f"Setting tenant context to {context.tenant_id}")
        return _tenant_context.set(context)

    @staticmethod
    def get_context() -> Optional[TenantContext]:
        """Retrieves the current tenant context."""
        return _tenant_context.get()

    @staticmethod
    def clear_context(token: contextvars.Token):
        """Clears the tenant context, usually called at the end of a request."""
        _tenant_context.reset(token)

    @staticmethod
    def get_tenant_id() -> str:
        """Helper to get the current tenant ID, raising if missing."""
        ctx = TenantContextManager.get_context()
        if not ctx or not ctx.tenant_id:
            raise RuntimeError("CRITICAL: Code executed without an active TenantContext!")
        return ctx.tenant_id
