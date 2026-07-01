import pytest
import os
import shutil
from src.thumbnails.manager import ThumbnailManager
from src.thumbnails.planner import ThumbnailPlanner
from src.thumbnails.models import ThumbnailConcept, ThumbnailLayout

def test_thumbnail_planner():
    planner = ThumbnailPlanner()
    script = {
        "title": "Learn DHCP",
        "hook": "Why your internet works.",
        "keywords": ["DHCP", "IP"]
    }
    concepts = planner.plan(script)
    assert len(concepts) == 2
    assert concepts[0].topic == "Learn DHCP"
    assert concepts[0].headline == "How DHCP Works"

def test_end_to_end_thumbnail_generation(tmp_path):
    # Use a temporary directory for output
    output_dir = str(tmp_path / "thumbnails")
    os.makedirs(output_dir, exist_ok=True)
    
    manager = ThumbnailManager()
    script = {
        "title": "Test Video",
        "hook": "Test Hook",
        "keywords": ["Test"]
    }
    
    result = manager.generate_thumbnails_for_script(script, output_dir)
    
    assert result is not None
    assert os.path.exists(result.selected_path)
    assert os.path.exists(result.metadata_path)
    assert len(result.variant_paths) > 0
    
    # Test caching
    result2 = manager.generate_thumbnails_for_script(script, output_dir)
    assert result2.selected_path == result.selected_path
