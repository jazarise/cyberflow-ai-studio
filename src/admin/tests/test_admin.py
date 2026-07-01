import pytest
import os
import shutil
from src.admin.manager import AdminManager
from src.admin.models import HealthState, AlertSeverity

def setup_module(module):
    if os.path.exists("data/storage/admin"):
        shutil.rmtree("data/storage/admin")

def test_admin_dashboard_generation():
    manager = AdminManager()
    
    # 1. Log an action
    manager.audit.log_action("admin", "DELETE", "Asset 123", "SUCCESS")
    
    # 2. Generate payload
    payload = manager.generate_dashboard_payload()
    
    # Basic assertions
    assert "health" in payload
    assert "metrics" in payload
    assert "costs" in payload
    assert "active_alerts" in payload
    assert "recent_audits" in payload
    assert "backups" in payload
    
    assert len(payload["recent_audits"]) == 1
    assert payload["recent_audits"][0]["user"] == "admin"
    
    # Instagram is mocked as offline by default, should trigger 1 alert
    alerts = payload["active_alerts"]
    assert len(alerts) >= 1
    assert any("Instagram" in a["source"] for a in alerts)

def test_alert_engine_deduplication():
    manager = AdminManager()
    
    # Trigger multiple evaluations
    manager.health.set_mock_state("API", HealthState.OFFLINE)
    
    manager.generate_dashboard_payload() # 1st eval
    manager.generate_dashboard_payload() # 2nd eval
    
    # Should only have 1 active alert for API OFFLINE
    api_alerts = [a for a in manager.alerts.get_active_alerts() if a.source == "API"]
    assert len(api_alerts) == 1
    assert api_alerts[0].severity == AlertSeverity.CRITICAL
    
    # Resolve it
    manager.alerts.resolve_alert(api_alerts[0].alert_id)
    api_alerts_after = [a for a in manager.alerts.get_active_alerts() if a.source == "API"]
    assert len(api_alerts_after) == 0

def test_backup_execution():
    manager = AdminManager()
    
    success = manager.backups.execute_backup()
    assert success is True
    
    status = manager.backups.get_status()
    assert status["status"] == "Success"
    assert status["last_backup_time"] is not None
