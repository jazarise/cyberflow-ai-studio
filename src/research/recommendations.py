import logging
from typing import List
from .models import EmergingTopic, Recommendation
from .mapper import CurriculumMapper
from .validator import RecommendationValidator

logger = logging.getLogger(__name__)

class RecommendationEngine:
    def __init__(self, mapper: CurriculumMapper, validator: RecommendationValidator):
        self.mapper = mapper
        self.validator = validator
        
    def generate_recommendations(self, topics: List[EmergingTopic]) -> List[Recommendation]:
        recommendations = []
        
        for topic in topics:
            mapping = self.mapper.map_topic_to_curriculum(topic)
            
            if mapping.get("is_new"):
                rec = Recommendation(
                    suggested_title=f"Introduction to {topic.topic_name}",
                    reason=f"Identified as emerging trend with {topic.confidence_score*100}% confidence based on {len(topic.signals)} signals.",
                    suggested_prerequisites=mapping.get("suggested_prerequisites", []),
                    topic=topic
                )
                
                if self.validator.validate(rec):
                    recommendations.append(rec)
                    
        return recommendations
