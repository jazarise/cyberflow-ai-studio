from datetime import date, timedelta
from typing import List, Optional
from .models import CalendarConfig
from src.curriculum.models import Domain

class CalendarEngine:
    def __init__(self, config: CalendarConfig = CalendarConfig()):
        self.config = config

    def get_next_available_date(self, after_date: date, target_domain: Optional[Domain] = None) -> date:
        """
        Finds the next logical date to publish. 
        If strict_mapping is true, it finds the next day-of-week that matches target_domain.
        Otherwise, it just returns after_date + 1 day.
        """
        next_date = after_date + timedelta(days=1)
        
        if self.config.strict_mapping and target_domain:
            # Find next matching weekday
            while next_date.weekday() not in self.config.domain_schedule or \
                  self.config.domain_schedule.get(next_date.weekday()) != target_domain:
                next_date += timedelta(days=1)
                
        return next_date
