from typing import Optional, List
import random
from .models import CurriculumGraph, LessonNode, Domain, Difficulty
from .prerequisites import PrerequisiteEngine
from .difficulty import DifficultyEngine

class LearningPlanner:
    def __init__(self, graph: CurriculumGraph):
        self.graph = graph
        self.last_domain: Optional[Domain] = None
        self.last_difficulty: Difficulty = Difficulty.BEGINNER

    def get_eligible_nodes(self, completed_ids: set[str]) -> List[LessonNode]:
        eligible = []
        for node_id, node in self.graph.nodes.items():
            if node_id not in completed_ids:
                if PrerequisiteEngine.are_prerequisites_met(node_id, self.graph, completed_ids):
                    eligible.append(node)
        return eligible

    def plan_next_lesson(self, completed_ids: set[str]) -> Optional[LessonNode]:
        eligible = self.get_eligible_nodes(completed_ids)
        if not eligible:
            return None
            
        # Multi-track Round-Robin logic: Try to pick a different domain than last time
        # if possible, to keep content varied.
        preferred_domains = set(Domain)
        if self.last_domain and len(eligible) > 1:
            # Only avoid last domain if we have other options
            domains_available = {n.domain for n in eligible}
            if len(domains_available) > 1:
                preferred_domains.discard(self.last_domain)
                
        # Score nodes based on difficulty progression and domain preference
        scored_nodes = []
        for node in eligible:
            score = 0
            # Domain penalty if we just did this domain and want to round-robin
            if node.domain not in preferred_domains:
                score += 5 
                
            score += DifficultyEngine.weight_difficulty(node, self.last_difficulty)
            scored_nodes.append((score, node))
            
        # Sort by lowest penalty
        scored_nodes.sort(key=lambda x: x[0])
        
        # Pick the best node (or randomly among the tied best)
        best_score = scored_nodes[0][0]
        best_candidates = [n for s, n in scored_nodes if s == best_score]
        selected = random.choice(best_candidates)
        
        # Update state for next time
        self.last_domain = selected.domain
        self.last_difficulty = selected.difficulty
        
        return selected
