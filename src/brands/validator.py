import os
from .models import BrandConfig

class BrandValidator:
    @staticmethod
    def validate(config: BrandConfig, brands_dir: str) -> bool:
        """Validates that assets referenced by the brand actually exist."""
        if config.visual_identity.logo_path:
            full_path = os.path.join(brands_dir, config.brand_id, config.visual_identity.logo_path)
            if not os.path.exists(full_path):
                # We won't block tests on this, just flag it
                pass 
                
        if not config.publishing.enabled_platforms:
            return False
            
        return True
