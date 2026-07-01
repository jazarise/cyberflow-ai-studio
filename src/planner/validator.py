from typing import List
from .models import PlannedLesson

class PlannerValidator:
    @staticmethod
    def validate_plan(plan: List[PlannedLesson]) -> bool:
        """Ensure no duplicates and dates are strictly increasing."""
        seen_ids = set()
        last_date = None
        
        for p in plan:
            if p.lesson.lesson_id in seen_ids:
                return False
            seen_ids.add(p.lesson.lesson_id)
            
            if last_date and p.planned_publish_date <= last_date:
                # In this specific pipeline, we don't publish 2 videos on the same day.
                # If we wanted to, we'd change this check.
                return False
            last_date = p.planned_publish_date
            
        return True
