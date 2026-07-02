import pytest
from src.workflow.system import SystemOperations
import os

def test_health_check(tmp_path):
    db_path = str(tmp_path / "test.db")
    ops = SystemOperations(db_path=db_path)
    health = ops.get_health()
    assert "status" in health
    assert "database" in health
    assert "gemini" in health
    assert "telegram" in health

def test_metrics(tmp_path):
    db_path = str(tmp_path / "test.db")
    ops = SystemOperations(db_path=db_path)
    metrics = ops.get_metrics()
    assert "uptime_seconds" in metrics
    assert "cpu_percent" in metrics
    assert "memory_mb" in metrics
    assert "total_jobs" in metrics

def test_backup_system(tmp_path):
    db_path = str(tmp_path / "test.db")
    
    import sqlite3
    with sqlite3.connect(db_path) as conn:
        conn.execute("CREATE TABLE dummy (id INTEGER PRIMARY KEY)")
        conn.commit()
        
    ops = SystemOperations(db_path=db_path)
    # Set backup dir to temp dir
    ops.backup_dir = str(tmp_path / "backups")
    os.makedirs(ops.backup_dir, exist_ok=True)
    
    result = ops.create_backup()
    assert result["success"] is True
    assert "filename" in result
    
    backups = ops.list_backups()
    assert len(backups) == 1
    assert backups[0]["filename"] == result["filename"]
