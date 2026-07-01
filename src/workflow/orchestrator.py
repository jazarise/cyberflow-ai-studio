from .jobs import JobRepository
from .recovery import RecoveryManager
from .dispatcher import Dispatcher
from .scheduler import Scheduler

class Orchestrator:
    def __init__(self):
        self.job_repo = JobRepository()
        self.recovery = RecoveryManager(self.job_repo)
        self.dispatcher = Dispatcher(self.job_repo)
        self.scheduler = Scheduler()

    def startup(self):
        """Initializes the orchestrator, recovers transient jobs, and is ready for events."""
        self.recovery.run_recovery()
