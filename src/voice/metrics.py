import logging
import time

logger = logging.getLogger(__name__)

class VoiceMetrics:
    def __init__(self):
        # In a real system, these would push to Prometheus/Datadog
        self.metrics = {
            "total_generations": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "failed_generations": 0,
            "total_latency_ms": 0,
            "total_characters_synthesized": 0
        }
        
    def record_generation(self, latency_ms: float, chars: int, cache_hit: bool, success: bool):
        self.metrics["total_generations"] += 1
        self.metrics["total_latency_ms"] += latency_ms
        if success:
            self.metrics["total_characters_synthesized"] += chars
        else:
            self.metrics["failed_generations"] += 1
            
        if cache_hit:
            self.metrics["cache_hits"] += 1
        else:
            self.metrics["cache_misses"] += 1
            
        # Log metrics periodically or on event
        logger.info(f"Voice Metrics Update: {self.metrics}")
