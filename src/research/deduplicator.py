import logging
from typing import List
from .models import TopicCluster

logger = logging.getLogger(__name__)

class DuplicateDetector:
    def __init__(self):
        # In reality, this queries the CurriculumEngine
        self.published_topics = ["DHCP", "DNS", "Basic Passwords"]

    def deduplicate(self, clusters: List[TopicCluster]) -> List[TopicCluster]:
        logger.info("Running duplicate detection against curriculum")
        
        for cluster in clusters:
            # If the cluster name or a topic closely matches published topics
            for pub in self.published_topics:
                if pub.lower() in cluster.cluster_name.lower():
                    cluster.is_duplicate = True
                    logger.info(f"Cluster {cluster.cluster_name} flagged as duplicate of {pub}")
                    break
        
        return clusters
