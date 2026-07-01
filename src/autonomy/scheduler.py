import logging
import time
import threading
from typing import Callable

logger = logging.getLogger(__name__)

class AutonomyScheduler:
    """Schedules periodic evaluations of platform state."""
    
    def __init__(self, interval_seconds: int = 60):
        self.interval_seconds = interval_seconds
        self.is_running = False
        self._thread = None

    def start(self, callback: Callable):
        if self.is_running:
            return
            
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, args=(callback,), daemon=True)
        self._thread.start()
        logger.info(f"Autonomy Scheduler started with {self.interval_seconds}s interval.")

    def stop(self):
        self.is_running = False
        if self._thread:
             self._thread.join(timeout=2.0)
        logger.info("Autonomy Scheduler stopped.")

    def _run_loop(self, callback: Callable):
        while self.is_running:
            try:
                callback()
            except Exception as e:
                logger.error(f"Error in scheduler callback: {e}")
            time.sleep(self.interval_seconds)
