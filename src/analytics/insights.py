from typing import List, Dict
from .models import VideoAnalytics

class InsightEngine:
    @staticmethod
    def extract_insights(scored_videos: List[dict]) -> Dict[str, any]:
        """
        Analyzes the top performing videos to find commonalities.
        """
        top_performers = [s["video"] for s in scored_videos if s["score"] > 1.2]
        
        if not top_performers:
            return {"top_tags": [], "top_domain": "None", "avg_duration": 0}
            
        tag_counts = {}
        domain_counts = {}
        total_duration = 0
        
        for video in top_performers:
            for tag in video.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            domain_counts[video.domain] = domain_counts.get(video.domain, 0) + 1
            total_duration += video.duration_seconds
            
        top_tags = sorted(tag_counts.keys(), key=lambda t: tag_counts[t], reverse=True)[:3]
        top_domain = max(domain_counts, key=domain_counts.get) if domain_counts else "None"
        avg_duration = total_duration / len(top_performers)
        
        return {
            "top_tags": top_tags,
            "top_domain": top_domain,
            "avg_duration": avg_duration
        }
