from .models import ApiRequest, ApiResponse
from .events import platform_events, PlatformEvent, PlatformEventType

class UnifiedApiGateway:
    """Central routing proxy for all API traffic."""
    
    def __init__(self, governance):
        self.governance = governance
        self.routes = {} # Mock in-memory routing table
        
    def register_route(self, prefix: str, handler):
        self.routes[prefix] = handler
        
    def handle_request(self, request: ApiRequest) -> ApiResponse:
        # 1. Authentication
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        identity = self.governance.authenticate(token)
        
        if not identity:
            platform_events.emit(PlatformEvent(event_type=PlatformEventType.AUTH_FAILED))
            return ApiResponse(status_code=401, body={"error": "Unauthorized"})
            
        request.identity = identity
        
        # 2. Authorization
        if not self.governance.authorize(identity, request.path):
            platform_events.emit(PlatformEvent(event_type=PlatformEventType.AUTH_FAILED))
            return ApiResponse(status_code=403, body={"error": "Forbidden"})
            
        # 3. Routing
        for prefix, handler in self.routes.items():
            if request.path.startswith(prefix):
                platform_events.emit(PlatformEvent(
                    event_type=PlatformEventType.API_REQUEST_ROUTED,
                    payload={"path": request.path}
                ))
                # Dispatch to subsystem handler
                return handler(request)
                
        return ApiResponse(status_code=404, body={"error": "Not Found"})
