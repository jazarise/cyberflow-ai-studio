import logging
import uuid
from typing import Optional
from .models import APIRequest, APIResponse
from .events import api_events, APIEvent, APIEventType
from src.security.auth.jwt import JWTManager
from src.multitenancy.tenant import TenantContextManager
from src.multitenancy.models import TenantContext
from src.security.api.rate_limit import RateLimiter

logger = logging.getLogger(__name__)

class APIGateway:
    """The central entry point for all API requests."""
    def __init__(self):
        self.jwt_manager = JWTManager()
        self.rate_limiter = RateLimiter()

    def process_request(self, request: APIRequest) -> APIResponse:
        request_id = str(uuid.uuid4())
        client_ip = request.headers.get("X-Forwarded-For", "127.0.0.1")
        
        # 1. Rate Limiting
        if not self.rate_limiter.check_limit(client_ip):
            return self._error_response(429, "Too Many Requests")
            
        # 2. Authentication
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            api_events.emit(APIEvent(event_type=APIEventType.AUTH_FAILED, request_id=request_id))
            return self._error_response(401, "Missing or invalid Authorization header")
            
        token = auth_header.split(" ")[1]
        decoded = self.jwt_manager.decode(token)
        if not decoded:
            api_events.emit(APIEvent(event_type=APIEventType.AUTH_FAILED, request_id=request_id))
            return self._error_response(401, "Token expired or invalid")
            
        user_id = decoded.get("sub")
        
        # 3. Tenant Resolution (Mock logic: extract org from header for MVP)
        tenant_id = request.headers.get("X-Tenant-ID")
        if not tenant_id:
            return self._error_response(400, "Missing X-Tenant-ID header")
            
        # 4. Context Injection
        ctx = TenantContext(tenant_id=tenant_id, user_id=user_id, request_id=request_id)
        token_ctx = TenantContextManager.set_context(ctx)
        
        api_events.emit(APIEvent(
            event_type=APIEventType.API_REQUEST_RECEIVED, 
            request_id=request_id,
            tenant_id=tenant_id,
            payload={"path": request.path, "method": request.method}
        ))
        
        try:
            # 5. Route to specific protocol (Mocked forwarding)
            response = self._forward_to_router(request)
            
            api_events.emit(APIEvent(
                event_type=APIEventType.API_RESPONSE_SENT,
                request_id=request_id,
                tenant_id=tenant_id,
                payload={"status_code": response.status_code}
            ))
            
            return response
            
        finally:
            TenantContextManager.clear_context(token_ctx)

    def _forward_to_router(self, request: APIRequest) -> APIResponse:
        # For MVP, just return a generic success
        return APIResponse(status_code=200, data={"message": "Success", "path": request.path})
        
    def _error_response(self, code: int, msg: str) -> APIResponse:
        return APIResponse(status_code=code, error=msg)
