import logging
from typing import List
from .models import TopicCluster

logger = logging.getLogger(__name__)

class CurriculumMapper:
    def __init__(self):
        pass

    def map_clusters(self, clusters: List[TopicCluster]) -> List[TopicCluster]:
        logger.info("Mapping clusters to curriculum domains")
        
        for cluster in clusters:
            if "Authentication" in cluster.cluster_name:
                cluster.recommended_domain = "Identity & Access Management"
            else:
                cluster.recommended_domain = "Emerging Threats"
                
        return clusters
