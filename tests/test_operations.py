import pytest
import os
from src.operations.models import HealthStatus, AlertSeverity, RetryPolicy
from src.operations.metrics import MetricsRegistry
from src.operations.health import HealthMonitor
from src.operations.alerts import AlertManager
from src.operations.retries import with_retry
from src.operations.backups import BackupManager
from src.operations.recovery import RecoveryManager
from src.operations.tracing import set_correlation_id, get_correlation_id

def test_metrics():
    registry = MetricsRegistry()
    registry.increment("jobs_run", 1)
    assert registry.get("jobs_run") == 1

def test_health_monitor():
    monitor = HealthMonitor()
    monitor.register_check("db", lambda: True)
    assert monitor.evaluate_system_health() == HealthStatus.HEALTHY
    
    monitor.register_check("api", lambda: False) # Failing check
    assert monitor.evaluate_system_health() == HealthStatus.DEGRADED

def test_alerts():
    manager = AlertManager()
    manager.fire("renderer", AlertSeverity.CRITICAL, "Out of memory")
    assert len(manager.active_alerts) == 1
    assert manager.active_alerts[0].component == "renderer"

def test_retry_policy():
    attempts = 0
    
    @with_retry(RetryPolicy(max_retries=3, base_delay_seconds=0))
    def flaky_func():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ValueError("Failed")
        return "Success"
        
    result = flaky_func()
    assert result == "Success"
    assert attempts == 3

def test_backup_and_recovery(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "test.txt").write_text("hello")
    
    backup_dir = tmp_path / "backups"
    manager = BackupManager(data_dir=str(data_dir), backup_dir=str(backup_dir))
    record = manager.create_backup()
    
    assert os.path.exists(record.path)
    assert record.size_bytes > 0

def test_checkpoints(tmp_path):
    manager = RecoveryManager(checkpoints_dir=str(tmp_path))
    manager.save_checkpoint("job_1", "START_RENDER", {"scene": 1})
    
    cp = manager.load_checkpoint("job_1")
    assert cp is not None
    assert cp.state_name == "START_RENDER"
    assert cp.payload["scene"] == 1

def test_tracing():
    cid = set_correlation_id("test_123")
    assert get_correlation_id() == "test_123"
