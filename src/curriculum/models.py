from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Dict, Optional

class Domain(str, Enum):
    NETWORKING = "networking"
    LINUX = "linux"
    WINDOWS = "windows"
    CLOUD = "cloud"
    SECURITY = "security"

class Difficulty(int, Enum):
    BEGINNER = 1
    INTERMEDIATE = 2
    ADVANCED = 3
    EXPERT = 4

class LessonNode(BaseModel):
    lesson_id: str
    title: str
    domain: Domain
    difficulty: Difficulty
    prerequisites: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)

class CurriculumGraph(BaseModel):
    nodes: Dict[str, LessonNode] = Field(default_factory=dict)
    
    def get_node(self, lesson_id: str) -> Optional[LessonNode]:
        return self.nodes.get(lesson_id)
