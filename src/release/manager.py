import logging
from .validation import PlatformValidator
from .benchmark import BenchmarkRunner
from .models import ReleaseCandidate
from .events import release_events, ReleaseEvent, ReleaseEventType

logger = logging.getLogger(__name__)

class ReleaseBlocked(Exception):
    pass

class ReleaseManager:
    """Orchestrates the GA release process."""
    
    def __init__(self):
        self.validator = PlatformValidator()
        self.benchmarker = BenchmarkRunner()
        
    def cut_release(self, version: str) -> ReleaseCandidate:
        logger.info(f"Initiating release process for {version}")
        
        report = self.validator.run_validation(version)
        if not report.is_valid:
            raise ReleaseBlocked(f"Validation failed for {version}. Cannot release.")
            
        benchmarks = self.benchmarker.run_suite(version)
        
        candidate = ReleaseCandidate(
            version=version,
            validation_report=report,
            benchmark_result=benchmarks,
            approved_for_ga=True
        )
        
        logger.info(f"CyberFlow {version} successfully reached General Availability!")
        release_events.emit(ReleaseEvent(
            event_type=ReleaseEventType.GENERAL_AVAILABILITY_RELEASED, 
            payload={"version": version}
        ))
        
        return candidate
