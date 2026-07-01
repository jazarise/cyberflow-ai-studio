import pytest
from src.production.release_manager import ReleaseManager
from src.production.events import eprph_events, EPRPHEventType

@pytest.fixture
def manager():
    return ReleaseManager()

def test_happy_path_certification(manager):
    events_fired = []
    def on_event(event):
        events_fired.append(event)
        
    eprph_events.subscribe(EPRPHEventType.RELEASE_CERTIFIED, on_event)
    eprph_events.subscribe(EPRPHEventType.DEPLOYMENT_APPROVED, on_event)
    
    cert = manager.certify_release(version="5.9.0", build_id="b100")
    
    assert cert is not None
    assert cert.is_production_ready is True
    assert cert.signature != ""
    assert len(events_fired) == 2
    assert events_fired[0].event_type == EPRPHEventType.RELEASE_CERTIFIED
    assert events_fired[1].event_type == EPRPHEventType.DEPLOYMENT_APPROVED

def test_security_gate_failure(manager):
    events_fired = []
    def on_event(event):
        events_fired.append(event)
        
    eprph_events.subscribe(EPRPHEventType.SECURITY_GATE_FAILED, on_event)
    eprph_events.subscribe(EPRPHEventType.RELEASE_CERTIFIED, on_event)
    
    # Force a security failure
    cert = manager.certify_release(
        version="5.9.1", 
        build_id="b101", 
        mock_vulnerabilities=["CVE-2026-9999"]
    )
    
    assert cert is None
    assert len(events_fired) == 1
    assert events_fired[0].event_type == EPRPHEventType.SECURITY_GATE_FAILED
    assert "CVE-2026-9999" in events_fired[0].payload["vulnerabilities"]
