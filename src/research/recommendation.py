import logging
from typing import List
from .models import TopicCluster, ResearchReport

logger = logging.getLogger(__name__)

class ReportRecommender:
    def __init__(self):
        pass

    def generate_report(self, job_id: str, clusters: List[TopicCluster]) -> ResearchReport:
        logger.info(f"Generating Research Report for job {job_id}")
        
        return ResearchReport(
            job_id=job_id,
            clusters=clusters,
            summary_stats={
                "total_clusters": len(clusters),
                "high_priority": sum(1 for c in clusters if c.priority == "High"),
                "duplicates": sum(1 for c in clusters if c.is_duplicate)
            }
        )
