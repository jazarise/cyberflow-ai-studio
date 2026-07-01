from typing import List, Dict
import statistics
from .models import VideoAnalytics

class TrendAnalyzer:
    @staticmethod
    def calculate_rolling_averages(videos: List[VideoAnalytics], window_size: int = 30) -> Dict[str, float]:
        """
        Calculates the median (to avoid outliers) for key metrics over the last N videos.
        """
        if not videos:
            return {"views": 0, "retention": 0}
            
        recent = sorted(videos, key=lambda v: v.published_date, reverse=True)[:window_size]
        
        all_views = []
        all_retention = []
        
        for video in recent:
            for platform, metrics in video.metrics.items():
                all_views.append(metrics.views)
                all_retention.append(metrics.retention_percentage)
                
        return {
            "views": statistics.median(all_views) if all_views else 0,
            "retention": statistics.median(all_retention) if all_retention else 0
        }
