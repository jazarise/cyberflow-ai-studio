import logging
from ..models import APIRequest, APIResponse, PaginatedResponse

logger = logging.getLogger(__name__)

class RESTRouter:
    """Mock router handling v1 REST paths."""
    
    def route(self, request: APIRequest) -> APIResponse:
        logger.info(f"REST Route: {request.method} {request.path}")
        
        if request.path.startswith("/api/v1/jobs"):
            return self.handle_jobs(request)
        elif request.path.startswith("/api/v1/assets"):
            return self.handle_assets(request)
            
        return APIResponse(status_code=404, error="Not Found")
        
    def handle_jobs(self, request: APIRequest) -> APIResponse:
        if request.method == "GET":
            # Simulate pagination
            page = int(request.query_params.get("page", 1))
            size = int(request.query_params.get("size", 10))
            
            paginated = PaginatedResponse(
                items=[{"job_id": f"job_{i}"} for i in range(size)],
                total=100,
                page=page,
                size=size,
                has_more=(page * size < 100)
            )
            return APIResponse(status_code=200, data=paginated.model_dump())
            
        return APIResponse(status_code=405, error="Method Not Allowed")
        
    def handle_assets(self, request: APIRequest) -> APIResponse:
        return APIResponse(status_code=200, data={"asset_id": "asset_99"})
