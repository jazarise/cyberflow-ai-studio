import pytest
from src.workflow.learning_paths import LearningPathRepository

def test_learning_paths(tmp_path):
    db_path = str(tmp_path / "test.db")
    repo = LearningPathRepository(db_path=db_path)
    
    # Create Path
    path = repo.create_path(title="Networking", description="Learn networking")
    assert path.title == "Networking"
    
    # Add Nodes
    repo.add_node_to_path(path.id, "job-1", 1)
    repo.add_node_to_path(path.id, "job-2", 2)
    
    # Retrieve
    paths = repo.get_all_paths()
    assert len(paths) == 1
    assert paths[0].title == "Networking"
    assert len(paths[0].nodes) == 2
    assert paths[0].nodes[0].job_id == "job-1"
    assert paths[0].nodes[0].order_index == 1
