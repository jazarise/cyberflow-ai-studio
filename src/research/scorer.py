import logging
from typing import List
from .models import TopicCluster

logger = logging.getLogger(__name__)

class OpportunityScorer:
    def __init__(self):
        pass

    def score(self, clusters: List[TopicCluster]) -> List[TopicCluster]:
        logger.info("Scoring topic clusters")
        
        for cluster in clusters:
            if not cluster.topics:
                continue
                
            # Aggregate scores
            avg_growth = sum(t.growth_score for t in cluster.topics) / len(cluster.topics)
            avg_edu = sum(t.education_score for t in cluster.topics) / len(cluster.topics)
            
            # Simple weighted formula
            cluster.overall_score = int((avg_growth * 0.4) + (avg_edu * 0.6))
            
            if cluster.overall_score > 90:
                cluster.priority = "High"
            elif cluster.overall_score > 70:
                cluster.priority = "Medium"
            else:
                cluster.priority = "Low"
                
        return sorted(clusters, key=lambda c: c.overall_score, reverse=True)
