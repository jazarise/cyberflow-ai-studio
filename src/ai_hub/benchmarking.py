from typing import Dict
from src.ai_hub.models import BenchmarkResult

class BenchmarkingEngine:
    """Evaluates and benchmarks models."""
    
    def __init__(self):
        self.history: Dict[str, list[BenchmarkResult]] = {}

    def record_benchmark(self, result: BenchmarkResult):
        if result.model_id not in self.history:
            self.history[result.model_id] = []
        self.history[result.model_id].append(result)

    def get_average_latency(self, model_id: str) -> float:
        if model_id not in self.history or not self.history[model_id]:
            return -1.0
        records = self.history[model_id]
        return sum(r.latency_ms for r in records) / len(records)
