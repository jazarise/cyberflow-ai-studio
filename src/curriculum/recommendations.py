from typing import List
from .models import CurriculumGraph, LessonNode
from .planner import LearningPlanner

class RecommendationEngine:
    @staticmethod
    def generate_recommendations(graph: CurriculumGraph, completed_ids: set[str], max_recs: int = 3) -> List[LessonNode]:
        """Looks at what could be planned next to offer recommendations."""
        planner = LearningPlanner(graph)
        eligible = planner.get_eligible_nodes(completed_ids)
        
        # Sort by fewest prerequisites first (easier to jump into)
        eligible.sort(key=lambda n: len(n.prerequisites))
        
        return eligible[:max_recs]
