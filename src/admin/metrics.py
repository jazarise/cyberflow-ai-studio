import random
from .models import SystemMetrics

class MetricsCollector:
    def __init__(self):
        pass

    def collect(self) -> SystemMetrics:
        # In a real system, we'd use psutil for CPU/RAM and query the RenderQueue for jobs.
        # For this MVP, we provide structured mock data to populate the dashboard.
        
        metrics = SystemMetrics(
            cpu_percent=round(random.uniform(20.0, 85.0), 1),
            memory_used_gb=round(random.uniform(8.0, 32.0), 1),
            disk_used_gb=round(random.uniform(100.0, 500.0), 1),
            active_jobs=random.randint(0, 10),
            queued_jobs=random.randint(0, 50),
            failed_jobs=random.randint(0, 5)
        )
        
        return metrics
