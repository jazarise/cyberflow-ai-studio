from .models import Priority

class PriorityEngine:
    @staticmethod
    def get_priority_from_source(source: str) -> Priority:
        if source.lower() == "telegram":
            return Priority.HIGH
        elif source.lower() == "analytics":
            return Priority.LOW
        return Priority.NORMAL
