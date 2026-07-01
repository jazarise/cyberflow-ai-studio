import pytest
from src.control_plane.control_plane import ControlPlane
from src.control_plane.models import ResourceNode, ResourceType, TelemetryPacket
from src.control_plane.events import eacp_events, EACPEventType

@pytest.fixture
def cp():
    return ControlPlane()

def test_registration(cp):
    node = ResourceNode(
        type=ResourceType.WORKER,
        name="gpu-worker-1",
        tenant_id="tenant-1"
    )
    
    cp.register_node(node)
    
    assert cp.registry.get_node(node.resource_id) is not None
    assert len(cp.registry.get_all()) == 1

def test_autonomous_remediation(cp):
    # Setup listener to verify autonomous action
    actions_fired = []
    def on_action(event):
        actions_fired.append(event)
        
    eacp_events.subscribe(EACPEventType.AUTONOMOUS_ACTION_STARTED, on_action)
    
    node = ResourceNode(type=ResourceType.WORKER, name="w1", tenant_id="tenant-1")
    cp.register_node(node)
    
    # Emit normal telemetry (no action)
    cp.ingest_telemetry(TelemetryPacket(
        resource_id=node.resource_id,
        metric_name="gpu_usage_pct",
        value=50.0
    ))
    
    assert len(actions_fired) == 0
    
    # Emit anomalous telemetry (triggers scale up)
    cp.ingest_telemetry(TelemetryPacket(
        resource_id=node.resource_id,
        metric_name="gpu_usage_pct",
        value=98.0
    ))
    
    assert len(actions_fired) == 1
    assert actions_fired[0].resource_id == node.resource_id
    assert actions_fired[0].payload["action"] == "SCALE_UP"

def test_security_blocking_remediation(cp):
    actions_fired = []
    def on_action(event):
        actions_fired.append(event)
        
    eacp_events.subscribe(EACPEventType.AUTONOMOUS_ACTION_STARTED, on_action)
    
    # Register an unauthorized node
    node = ResourceNode(type=ResourceType.WORKER, name="w2", tenant_id="unauthorized_tenant")
    cp.register_node(node)
    
    # Emit anomalous telemetry
    cp.ingest_telemetry(TelemetryPacket(
        resource_id=node.resource_id,
        metric_name="gpu_usage_pct",
        value=99.0
    ))
    
    # Health analyzer caught it, but Security Manager blocked the autoscaler
    assert len(actions_fired) == 0
