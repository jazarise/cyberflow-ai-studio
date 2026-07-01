import logging
from typing import List, Dict
from .models import MetricPoint

logger = logging.getLogger(__name__)

class TimeSeriesWarehouse:
    """In-memory mock of an OLAP Time-Series database (like ClickHouse)."""
    
    def __init__(self):
        self.data: List[MetricPoint] = []
        
    def insert(self, point: MetricPoint):
        self.data.append(point)
        
    def query(self, tenant_id: str, metric_name: str) -> List[MetricPoint]:
        """Fetch historical points for a tenant/metric."""
        # This enforces strict tenant isolation at the data layer
        return [
            p for p in self.data 
            if p.tenant_id == tenant_id and p.name == metric_name
        ]
        
    def aggregate_avg(self, tenant_id: str, metric_name: str) -> float:
        points = self.query(tenant_id, metric_name)
        if not points:
            return 0.0
        return sum(p.value for p in points) / len(points)
