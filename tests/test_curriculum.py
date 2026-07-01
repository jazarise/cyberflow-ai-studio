import pytest
import os
from src.curriculum.models import CurriculumGraph, LessonNode, Domain, Difficulty
from src.curriculum.prerequisites import PrerequisiteEngine, CycleDetectedError, MissingPrerequisiteError
from src.curriculum.planner import LearningPlanner
from src.curriculum.validator import CurriculumValidator

def test_prerequisite_engine():
    graph = CurriculumGraph()
    graph.nodes["A"] = LessonNode(lesson_id="A", title="A", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER, prerequisites=[])
    graph.nodes["B"] = LessonNode(lesson_id="B", title="B", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER, prerequisites=["A"])
    
    assert PrerequisiteEngine.validate_dag(graph) == True
    assert PrerequisiteEngine.are_prerequisites_met("B", graph, set()) == False
    assert PrerequisiteEngine.are_prerequisites_met("B", graph, {"A"}) == True

def test_cycle_detection():
    graph = CurriculumGraph()
    graph.nodes["A"] = LessonNode(lesson_id="A", title="A", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER, prerequisites=["B"])
    graph.nodes["B"] = LessonNode(lesson_id="B", title="B", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER, prerequisites=["A"])
    
    with pytest.raises(CycleDetectedError):
        PrerequisiteEngine.validate_dag(graph)

def test_learning_planner():
    graph = CurriculumGraph()
    graph.nodes["A"] = LessonNode(lesson_id="A", title="A", domain=Domain.NETWORKING, difficulty=Difficulty.BEGINNER, prerequisites=[])
    graph.nodes["B"] = LessonNode(lesson_id="B", title="B", domain=Domain.LINUX, difficulty=Difficulty.BEGINNER, prerequisites=[])
    graph.nodes["C"] = LessonNode(lesson_id="C", title="C", domain=Domain.NETWORKING, difficulty=Difficulty.INTERMEDIATE, prerequisites=["A"])
    
    planner = LearningPlanner(graph)
    
    # Initially A and B are eligible
    eligible = planner.get_eligible_nodes(set())
    assert len(eligible) == 2
    
    # Pick a lesson
    first_lesson = planner.plan_next_lesson(set())
    assert first_lesson.lesson_id in ["A", "B"]
    
    # Assuming A is completed, now B and C are eligible. 
    # Because A was networking, round-robin prefers B (Linux).
    planner.last_domain = Domain.NETWORKING
    second_lesson = planner.plan_next_lesson({"A"})
    assert second_lesson.lesson_id == "B"
    
def test_yaml_loading(tmp_path):
    yaml_content = """
- lesson_id: linux_01
  title: Intro to Linux
  domain: linux
  difficulty: 1
  prerequisites: []
  tags: []
"""
    d = tmp_path / "curricula"
    d.mkdir()
    p = d / "linux.yaml"
    p.write_text(yaml_content)
    
    graph = CurriculumValidator.load_and_validate(str(d))
    assert "linux_01" in graph.nodes
    assert graph.nodes["linux_01"].domain == Domain.LINUX
