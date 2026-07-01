from typing import Dict, List
from .models import VideoAnalytics

class ScoringEngine:
    @staticmethod
    def score_videos(videos: List[VideoAnalytics], baselines: Dict[str, float]) -> List[dict]:
        """
        Returns a list of dictionaries with the video and its computed engagement score.
        Score > 1.0 means it performed above the rolling baseline.
        """
        scored = []
        base_views = baselines.get("views", 1) or 1 # prevent div by zero
        
        for video in videos:
            total_views = sum(m.views for m in video.metrics.values())
            # Very simplistic scoring: ratio of views to baseline median
            score = total_views / base_views
            scored.append({"video": video, "score": score})
            
        return sorted(scored, key=lambda x: x["score"], reverse=True)
