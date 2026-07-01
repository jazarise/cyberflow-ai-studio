import logging
from typing import List
from .models import TrendTopic, TopicCluster

logger = logging.getLogger(__name__)

class TopicClusterer:
    def __init__(self):
        pass

    def cluster(self, topics: List[TrendTopic]) -> List[TopicCluster]:
        logger.info("Clustering topics")
        
        # Mock clustering logic
        # If topics share keywords or we use embeddings
        clusters = []
        auth_topics = [t for t in topics if "Passkeys" in t.name or "FIDO2" in t.name]
        
        if auth_topics:
            clusters.append(
                TopicCluster(
                    cluster_name="Authentication",
                    topics=auth_topics
                )
            )
            
        # Any leftovers go to a generic cluster
        clustered_names = {t.name for c in clusters for t in c.topics}
        other_topics = [t for t in topics if t.name not in clustered_names]
        
        if other_topics:
            clusters.append(
                TopicCluster(
                    cluster_name="General Security",
                    topics=other_topics
                )
            )
            
        logger.info(f"Created {len(clusters)} clusters")
        return clusters
