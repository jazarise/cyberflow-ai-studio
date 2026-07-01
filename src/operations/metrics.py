from typing import Dict
from .logging import setup_logger

logger = setup_logger(__name__)

class MetricsRegistry:
    def __init__(self):
        self.counters: Dict[str, int] = {}
        
    def increment(self, metric_name: str, value: int = 1):
        if metric_name not in self.counters:
            self.counters[metric_name] = 0
        self.counters[metric_name] += value
        logger.info(f"Metric updated: {metric_name} = {self.counters[metric_name]}")
        
    def get(self, metric_name: str) -> int:
        return self.counters.get(metric_name, 0)
