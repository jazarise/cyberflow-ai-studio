import uuid
import contextvars

# Context variable for correlation ID
correlation_id_ctx = contextvars.ContextVar("correlation_id", default=None)

def set_correlation_id(cid: str = None) -> str:
    if not cid:
        cid = str(uuid.uuid4())
    correlation_id_ctx.set(cid)
    return cid

def get_correlation_id() -> str:
    return correlation_id_ctx.get()
