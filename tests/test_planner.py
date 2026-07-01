import pytest
from datetime import date
from src.planner.models import PlannedLesson, CalendarConfig
from src.planner.calendar import CalendarEngine
from src.planner.validator import PlannerValidator
from src.curriculum.models import LessonNode, Domain, Difficulty

def test_calendar_engine_sequential():
    config = CalendarConfig(strict_mapping=False)
    calendar = CalendarEngine(config)
    
    start_date = date(2026, 1, 1)
    next_date = calendar.get_next_available_date(start_date)
    assert next_date == date(2026, 1, 2)

def test_calendar_engine_strict():
    # 0 = Monday. Let's say networking is only on Mondays.
    config = CalendarConfig(strict_mapping=True, domain_schedule={0: Domain.NETWORKING})
    calendar = CalendarEngine(config)
    
    # 2026-01-01 is a Thursday (3)
    start_date = date(2026, 1, 1)
    
    # The next Monday is 2026-01-05
    next_date = calendar.get_next_available_date(start_date, target_domain=Domain.NETWORKING)
    assert next_date == date(2026, 1, 5)

def test_validator():
    n1 = LessonNode(lesson_id="A", title="A", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER)
    n2 = LessonNode(lesson_id="B", title="B", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER)
    
    p1 = PlannedLesson(lesson=n1, planned_publish_date=date(2026, 1, 1))
    p2 = PlannedLesson(lesson=n2, planned_publish_date=date(2026, 1, 2))
    p3 = PlannedLesson(lesson=n2, planned_publish_date=date(2026, 1, 3)) # Duplicate lesson
    
    assert PlannerValidator.validate_plan([p1, p2]) == True
    assert PlannerValidator.validate_plan([p1, p2, p3]) == False
    
    p4 = PlannedLesson(lesson=n2, planned_publish_date=date(2026, 1, 1)) # Date collision with p1
    assert PlannerValidator.validate_plan([p1, p4]) == False
