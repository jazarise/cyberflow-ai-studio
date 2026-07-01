from .models import PlannedLesson
from .calendar import CalendarEngine
from src.curriculum.models import LessonNode
from datetime import date

class Scheduler:
    def __init__(self, calendar: CalendarEngine):
        self.calendar = calendar
        
    def schedule_lesson(self, lesson: LessonNode, last_date: date) -> PlannedLesson:
        next_date = self.calendar.get_next_available_date(last_date, lesson.domain)
        return PlannedLesson(
            lesson=lesson,
            planned_publish_date=next_date
        )
