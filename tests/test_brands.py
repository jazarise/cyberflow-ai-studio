import pytest
from src.brands.manager import BrandManager
from src.brands.selector import BrandSelector
from src.brands.scheduler import BrandScheduler
from datetime import datetime

def test_inheritance(tmp_path):
    # Setup mock file structure
    brands_dir = tmp_path / "brands"
    brands_dir.mkdir()
    
    base_dir = brands_dir / "_base"
    base_dir.mkdir()
    with open(base_dir / "settings.yaml", "w") as f:
        f.write('''
brand_name: "Base"
visual_identity:
  colors:
    bg: "black"
    text: "white"
  fonts:
    main: "Inter"
        ''')
        
    net_dir = brands_dir / "networking"
    net_dir.mkdir()
    with open(net_dir / "settings.yaml", "w") as f:
        f.write('''
brand_name: "Net Brand"
visual_identity:
  colors:
    bg: "blue"
        ''')
        
    manager = BrandManager(str(brands_dir))
    manager.load_brands()
    
    net_brand = manager.get_brand("networking")
    
    # Should override
    assert net_brand.brand_name == "Net Brand"
    assert net_brand.visual_identity.colors["bg"] == "blue"
    
    # Should inherit
    assert net_brand.visual_identity.colors["text"] == "white"
    assert net_brand.visual_identity.fonts["main"] == "Inter"

def test_context_selector():
    # ContextVars are empty by default
    assert BrandSelector.get_active_brand() is None
    
    from src.brands.models import BrandConfig
    dummy = BrandConfig(brand_name="Test", brand_id="test")
    
    BrandSelector.set_active_brand(dummy)
    assert BrandSelector.get_active_brand().brand_id == "test"

def test_scheduler():
    from src.brands.models import BrandConfig
    config = BrandConfig(brand_name="Test", brand_id="test", schedule=["Monday"])
    
    # Mocking Monday
    monday = datetime(2026, 7, 6) # July 6, 2026 is a Monday
    assert BrandScheduler.is_scheduled_today(config, monday) is True
    
    # Mocking Tuesday
    tuesday = datetime(2026, 7, 7)
    assert BrandScheduler.is_scheduled_today(config, tuesday) is False
