import pytest
from src.plugins.manager import PluginManager
from src.plugins.models import Capability, EventType
from src.plugins.events import global_event_bus
import os

def test_plugin_discovery_and_capability_resolution():
    # Uses the actual plugins/publishers/dummy folder created in the setup
    manager = PluginManager(plugins_dir="plugins")
    manager.discover_and_load()
    
    # Check if the registry loaded the dummy publisher
    provider = manager.get_provider(Capability.PUBLISHER, "dummy")
    assert provider is not None
    
    # Verify it implements the interface
    assert hasattr(provider, "publish")
    success = provider.publish("/test/vid.mp4", {})
    assert success is True

def test_event_pubsub():
    test_val = {"triggered": False}
    
    def on_event(payload):
        test_val["triggered"] = True
        assert payload["id"] == 123
        
    global_event_bus.subscribe(EventType.VIDEO_RENDERED, on_event)
    global_event_bus.publish(EventType.VIDEO_RENDERED, {"id": 123})
    
    assert test_val["triggered"] is True
