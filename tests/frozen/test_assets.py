import pytest
import json
import os
from pathlib import Path
from src.assets import AssetManager, AssetConfig

@pytest.fixture
def mock_asset_env(tmp_path):
    # Setup mock asset directory structure
    assets_dir = tmp_path / "assets"
    assets_dir.mkdir()
    
    networking_dir = assets_dir / "networking" / "routers"
    networking_dir.mkdir(parents=True)
    
    # Create a dummy image
    dummy_image = networking_dir / "generic.png"
    dummy_image.write_bytes(b"dummy image content")
    
    # Create registry
    registry_file = assets_dir / "registry.json"
    registry_data = {
        "assets": [
            {
                "id": "net_router_generic",
                "name": "Generic Router Icon",
                "path": "networking/routers/generic.png",
                "category": "networking",
                "type": "image",
                "tags": ["router", "hardware"]
            },
            {
                "id": "missing_file",
                "name": "Missing",
                "path": "networking/routers/missing.png",
                "category": "networking",
                "type": "image",
                "tags": ["missing"]
            }
        ]
    }
    registry_file.write_text(json.dumps(registry_data))
    
    config = AssetConfig(base_dir=str(assets_dir), registry_file="registry.json")
    return config

def test_asset_manager_loading_and_search(mock_asset_env):
    manager = AssetManager(mock_asset_env)
    
    # Test registry loading
    assert "net_router_generic" in manager.registry
    
    # Test search by category
    net_assets = manager.get_by_category("networking")
    assert len(net_assets) == 2
    
    # Test search by tags
    router_assets = manager.get_by_tags(["router"])
    assert len(router_assets) == 1
    assert router_assets[0].id == "net_router_generic"
    
    # Test fuzzy search
    results = manager.search("generic router")
    assert len(results) == 1

def test_asset_caching(mock_asset_env):
    manager = AssetManager(mock_asset_env)
    
    # Cache should be empty initially
    assert manager.cache.get("net_router_generic") is None
    
    # First read fetches from disk and caches
    data1 = manager.get_asset_bytes("net_router_generic")
    assert data1 == b"dummy image content"
    
    # Second read should come from cache
    data2 = manager.cache.get("net_router_generic")
    assert data2 == b"dummy image content"

def test_asset_validation(mock_asset_env):
    manager = AssetManager(mock_asset_env)
    
    # The 'missing_file' asset points to a non-existent file
    assert manager.validate_all() is False
    errors = manager.validator.validate_registry(manager.registry)
    assert len(errors) == 1
    assert "File not found" in errors[0]
