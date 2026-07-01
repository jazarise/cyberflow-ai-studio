from typing import List
from .models import PlatformMetric

class TelemetryCollector:
    """Ingests raw metrics from the platform."""
    def __init__(self):
        self.metrics = []

    def ingest(self, metric: PlatformMetric):
        self.metrics.append(metric)
