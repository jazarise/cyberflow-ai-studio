import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class TelemetryCollector:
    """Ingests metrics from across the platform."""
    
    def __init__(self):
        self.raw_metrics = []

    def ingest(self, source: str, metric: str, value: float):
        self.raw_metrics.append({
            "source": source,
            "metric": metric,
            "value": value,
            "timestamp": self._get_time()
        })
        
    def _get_time(self):
        import time
        return time.time()
