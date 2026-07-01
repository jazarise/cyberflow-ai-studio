import logging
from typing import List
from .manager import BrandManager
from .selector import BrandSelector
from .validator import BrandValidator
from .models import BrandConfig

logger = logging.getLogger(__name__)

class BrandEngine:
    def __init__(self, brands_dir: str = "brands"):
        self.manager = BrandManager(brands_dir)
        self.brands_dir = brands_dir
        self.manager.load_brands()
        
    def get_all_brands(self) -> List[BrandConfig]:
        return list(self.manager.brands.values())
        
    def set_active(self, brand_id: str) -> bool:
        brand = self.manager.get_brand(brand_id)
        if not brand:
            logger.error(f"Brand '{brand_id}' not found.")
            return False
            
        is_valid = BrandValidator.validate(brand, self.brands_dir)
        if not is_valid:
            logger.warning(f"Brand '{brand_id}' failed validation, but setting active anyway.")
            
        BrandSelector.set_active_brand(brand)
        logger.info(f"Active brand set to: {brand.brand_name}")
        return True
