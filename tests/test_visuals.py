import pytest
import os
from src.visuals.asset_manager import AssetManager
from src.visuals.selector import AssetSelector
from src.visuals.timeline import TimelinePlanner
from src.visuals.models import VisualAsset

@pytest.fixture
def mock_asset_manager(tmp_path):
    manager = AssetManager(str(tmp_path))
    # Inject mock assets
    manager.assets["icons_router"] = VisualAsset(id="icons_router", filepath="/fake/router.png", category="icons", tags=["networking", "router"], format="png")
    manager.assets["icons_switch"] = VisualAsset(id="icons_switch", filepath="/fake/switch.png", category="icons", tags=["networking", "switch"], format="png")
    return manager

def test_asset_selector(mock_asset_manager):
    selector = AssetSelector(mock_asset_manager)
    # Search for router
    asset = selector.find_best_asset(["networking", "router"], category="icons")
    assert asset is not None
    assert asset.id == "icons_router"

def test_timeline_planner(mock_asset_manager):
    planner = TimelinePlanner()
    
    storyboard = {
        "scenes": [
            {"narration_snippet": "Welcome to networking", "required_assets": ["router"], "duration_seconds": 5},
            {"narration_snippet": "Here is a list", "required_assets": ["list_of_ports"], "duration_seconds": 5}
        ]
    }

    plan = planner.create_plan("test_1", storyboard)
    assert len(plan.scenes) == 2

    # Verify scene properties
    assert plan.scenes[0].duration == 5.0
    assert len(plan.scenes[0].objects) == 1
    assert plan.scenes[0].objects[0].asset_ref == "router"
    
    # Subtitles were chunked
    assert len(plan.scenes[0].subtitles) > 0
    assert plan.scenes[0].subtitles[0].text == "Welcome to networking"
