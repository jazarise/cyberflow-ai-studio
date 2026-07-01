import pytest
from src.platform.bootstrap import PlatformBootstrap
from src.platform.models import PlatformState, ApiRequest, ApiResponse, IdentityContext, SubsystemStatus
from src.platform.gateway import UnifiedApiGateway
from src.platform.governance import GovernanceLayer
from src.platform.diagnostics import DiagnosticsManager
from src.platform.health import HealthProber

def test_bootstrap_sequence():
    bootstrap = PlatformBootstrap()
    
    # Mocking a valid environment
    bootstrap.validator.validate = lambda: True
    
    # Mocking subsystem load steps
    def load_control_plane():
        bootstrap.runtime.register("control_plane", {"status": "ok"})
        
    def load_ai_hub():
        bootstrap.runtime.register("ai_hub", {"status": "ok"})
        
    bootstrap.sequence.add_step(load_control_plane)
    bootstrap.sequence.add_step(load_ai_hub)
    
    success = bootstrap.start()
    
    assert success is True
    assert bootstrap.state == PlatformState.READY
    assert bootstrap.runtime.get("control_plane") is not None
    assert bootstrap.runtime.get("ai_hub") is not None

def test_gateway_routing_and_governance():
    gov = GovernanceLayer()
    gateway = UnifiedApiGateway(gov)
    
    # Mock subsystem endpoint
    def mock_workflow_handler(req: ApiRequest):
        return ApiResponse(status_code=200, body={"workflow_id": "123"})
        
    gateway.register_route("/api/v1/workflow", mock_workflow_handler)
    
    # 1. Unauthenticated Request -> 401
    bad_req = ApiRequest(path="/api/v1/workflow", method="POST", headers={"Authorization": "Bearer bad-token"})
    resp1 = gateway.handle_request(bad_req)
    assert resp1.status_code == 401
    
    # 2. Authenticated but Unauthorized (Admin route) -> 403
    user_req = ApiRequest(path="/api/v1/admin/settings", method="GET", headers={"Authorization": "Bearer valid-user-token"})
    resp2 = gateway.handle_request(user_req)
    assert resp2.status_code == 403
    
    # 3. Successful Route
    good_req = ApiRequest(path="/api/v1/workflow/start", method="POST", headers={"Authorization": "Bearer valid-user-token"})
    resp3 = gateway.handle_request(good_req)
    assert resp3.status_code == 200
    assert resp3.body["workflow_id"] == "123"
    assert good_req.identity is not None # Identity context injected

def test_platform_diagnostics():
    bootstrap = PlatformBootstrap()
    bootstrap.runtime.register("ai_hub", {})
    bootstrap.runtime.register("workflow_engine", {})
    
    prober = HealthProber()
    # Mock the ping to return UNHEALTHY for workflow_engine
    def mock_ping(name: str):
        if name == "workflow_engine":
            return SubsystemStatus.UNHEALTHY
        return SubsystemStatus.HEALTHY
    prober.ping = mock_ping
    
    diagnostics = DiagnosticsManager(bootstrap.runtime, prober)
    report = diagnostics.run_diagnostics()
    
    assert report.platform_state == PlatformState.DEGRADED
    assert len(report.issues) == 1
    assert "workflow_engine" in report.issues[0]
