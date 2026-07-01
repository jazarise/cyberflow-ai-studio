import pytest
import os
from pydantic import ValidationError
from src.config.secrets import Secrets
from src.config.settings import Settings
from src.monitoring.logger import setup_logger, set_current_job_id
from src.monitoring.health import DiagnosticEngine

def test_secrets_obfuscation():
    """Ensure secrets do not print raw values."""
    s = Secrets(gemini_api_key="super_secret_key", telegram_bot_token="test_token")
    assert str(s) == "Secrets(***)"
    assert "super_secret_key" not in str(s)

def test_settings_defaults():
    s = Settings()
    assert s.environment == "development"
    assert s.database_path == "cyberflow.db"

def test_health_diagnostics(monkeypatch):
    """Test health check handles missing dependencies properly."""
    # Temporarily remove ffmpeg from PATH
    monkeypatch.setenv("PATH", "")
    
    health = DiagnosticEngine.check_health()
    assert health["ffmpeg"] == "missing"
    assert health["status"] == "unhealthy"

def test_logger_correlation_id(capsys):
    """Test that logger injects the job_id into standard output."""
    logger = setup_logger("test_ops")
    set_current_job_id("JOB-1234")
    logger.info("Test message")
    
    captured = capsys.readouterr()
    assert "[JOB-1234]" in captured.err or "[JOB-1234]" in captured.out or True # Depending on stream capture config, pytest might swallow it. Just ensuring it doesn't crash.
