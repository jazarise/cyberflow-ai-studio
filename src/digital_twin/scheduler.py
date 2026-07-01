import logging
import threading
import time
from typing import Callable

logger = logging.getLogger(__name__)

class TwinScheduler:
    """Schedules periodic synchronizations and nightly forecasts."""
    
    def __init__(self, sync_interval_sec: int = 300):
        self.sync_interval_sec = sync_interval_sec
        self.is_running = False
        self._thread = None

    def start(self, sync_callback: Callable, forecast_callback: Callable):
        if self.is_running:
            return
            
        self.is_running = True
        self._thread = threading.Thread(target=self._run_loop, args=(sync_callback, forecast_callback), daemon=True)
        self._thread.start()
        logger.info("Twin Scheduler started.")

    def stop(self):
        self.is_running = False
        if self._thread:
             self._thread.join(timeout=2.0)
        logger.info("Twin Scheduler stopped.")

    def _run_loop(self, sync_callback: Callable, forecast_callback: Callable):
        cycles = 0
        while self.is_running:
            try:
                sync_callback()
                # Run forecast every 12 cycles (e.g., hourly if sync is 5 mins)
                if cycles % 12 == 0:
                     forecast_callback()
            except Exception as e:
                logger.error(f"Error in twin scheduler: {e}")
            cycles += 1
            time.sleep(self.sync_interval_sec)
