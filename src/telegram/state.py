from typing import Dict
from .models import JobState

class StateManager:
    """In-memory state manager for jobs."""
    def __init__(self):
        self._jobs: Dict[str, JobState] = {}

    def update_state(self, lesson_id: str, state: JobState):
        self._jobs[lesson_id] = state

    def get_state(self, lesson_id: str) -> JobState:
        return self._jobs.get(lesson_id, JobState.GENERATING)

    def get_all_jobs(self) -> Dict[str, JobState]:
        return self._jobs

# Global state manager instance
state_manager = StateManager()
