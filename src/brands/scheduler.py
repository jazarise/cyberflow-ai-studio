from datetime import datetime
from .models import BrandConfig

class BrandScheduler:
    @staticmethod
    def is_scheduled_today(config: BrandConfig, current_date: datetime = None) -> bool:
        """Returns True if the brand is scheduled to publish on the current day."""
        if not config.schedule:
            # If no explicit schedule, assume daily
            return True
            
        dt = current_date or datetime.now()
        current_day = dt.strftime("%A")
        
        return current_day in config.schedule
