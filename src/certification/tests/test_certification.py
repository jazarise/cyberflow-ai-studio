import pytest
from src.certification.enterprise_certifier import EnterpriseCertifier
from src.certification.events import pcec_events, PCECEventType

@pytest.fixture
def certifier():
    return EnterpriseCertifier()

def test_v1_enterprise_release(certifier):
    events_fired = []
    def on_event(event):
        events_fired.append(event)
        
    pcec_events.subscribe(PCECEventType.ENTERPRISE_CERTIFIED, on_event)
    pcec_events.subscribe(PCECEventType.VERSION_1_RELEASED, on_event)
    
    archive = certifier.release_version("1.0.0")
    
    # Assert Archive Construction
    assert archive is not None
    assert archive.version == "1.0.0"
    assert archive.cert.is_enterprise_certified is True
    assert archive.cert.signature != ""
    assert archive.sdk.language == "python"
    
    # Assert Events
    assert len(events_fired) == 2
    assert events_fired[0].event_type == PCECEventType.ENTERPRISE_CERTIFIED
    assert events_fired[1].event_type == PCECEventType.VERSION_1_RELEASED
    assert events_fired[1].payload["tag"] == "CyberFlow AI Studio 1.0.0 Enterprise"
