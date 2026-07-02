import pytest
from src.workflow.versions import VersionRepository

def test_versions(tmp_path):
    db_path = str(tmp_path / "test.db")
    repo = VersionRepository(db_path=db_path)
    
    repo.save_version("job-1", "script", '{"text": "v1"}')
    repo.save_version("job-1", "script", '{"text": "v2"}')
    repo.save_version("job-1", "blueprint", '{"scenes": []}')
    
    versions = repo.get_versions("job-1")
    assert len(versions) == 3
    
    script_versions = repo.get_versions("job-1", "script")
    assert len(script_versions) == 2
    # Newest first
    assert script_versions[0].content == '{"text": "v2"}'
    assert script_versions[1].content == '{"text": "v1"}'
