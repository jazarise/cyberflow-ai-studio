import logging
import threading
import time

logger = logging.getLogger(__name__)

class OptimizationScheduler:
    def __init__(self, engine, interval_sec=600):
        self.engine = engine
        self.interval_sec = interval_sec
        self.is_running = False
        self._thread = None

    def start(self):
        if not self.is_running:
            self.is_running = True
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
            logger.info("AOE Scheduler started.")

    def stop(self):
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            
    def _run(self):
        while self.is_running:
            try:
                self.engine.run_cycle()
                self.engine.process_queue()
            except Exception as e:
                logger.error(f"AOE Cycle Error: {e}")
            time.sleep(self.interval_sec)
