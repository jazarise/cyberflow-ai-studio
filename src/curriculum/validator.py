import yaml
import os
from .models import CurriculumGraph, LessonNode, Domain, Difficulty
from .prerequisites import PrerequisiteEngine

class CurriculumValidator:
    @staticmethod
    def load_and_validate(directory: str) -> CurriculumGraph:
        graph = CurriculumGraph()
        
        # Load all yaml files
        for filename in os.listdir(directory):
            if filename.endswith(".yaml"):
                filepath = os.path.join(directory, filename)
                with open(filepath, 'r') as f:
                    data = yaml.safe_load(f)
                    for item in data:
                        node = LessonNode(**item)
                        graph.nodes[node.lesson_id] = node
                        
        # Validate graph
        PrerequisiteEngine.validate_dag(graph)
        return graph
