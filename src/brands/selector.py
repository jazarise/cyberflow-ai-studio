from contextvars import ContextVar
from typing import Optional
from .models import BrandConfig

_active_brand: ContextVar[Optional[BrandConfig]] = ContextVar("active_brand", default=None)

class BrandSelector:
    @staticmethod
    def set_active_brand(brand: BrandConfig):
        """Sets the active brand context globally for the current async flow."""
        _active_brand.set(brand)
        
    @staticmethod
    def get_active_brand() -> Optional[BrandConfig]:
        """Retrieves the active brand context."""
        return _active_brand.get()
