import pytest
import time
from src.security.auth.manager import AuthManager
from src.security.auth.jwt import JWTManager
from src.security.authorization.evaluator import PolicyEvaluator
from src.security.secrets.vault import SecretsManager
from src.security.api.rate_limit import RateLimiter
from src.security.monitoring.dashboard import SecurityDashboard
from src.security.models import User

def test_jwt_lifecycle():
    jwt_mgr = JWTManager(secret_key="test_key")
    payload = {"sub": "user_123", "role": "Admin"}
    
    token = jwt_mgr.encode(payload, expires_in_seconds=60)
    decoded = jwt_mgr.decode(token)
    
    assert decoded is not None
    assert decoded["sub"] == "user_123"
    assert decoded["role"] == "Admin"
    
def test_auth_manager_login():
    mgr = AuthManager()
    
    # Valid login
    user = mgr.login("admin", "password123")
    assert user is not None
    assert user.role == "Admin"
    
    # Invalid login
    bad_user = mgr.login("admin", "wrongpassword")
    assert bad_user is None
    
def test_policy_evaluator_abac():
    evaluator = PolicyEvaluator()
    admin_user = User(user_id="u_admin", username="admin", role="Admin")
    editor_user = User(user_id="u_editor", username="editor", role="Editor")
    
    # Resource belongs to u_admin
    resource_attrs = {"resource_owner": "u_admin"}
    
    # Admin owns it, allowed
    assert evaluator.evaluate(admin_user, "edit_workflow", resource_attrs) is True
    
    # Editor does NOT own it, denied
    assert evaluator.evaluate(editor_user, "edit_workflow", resource_attrs) is False
    
def test_rate_limiter():
    # Limit to 2 requests per minute
    limiter = RateLimiter(requests_per_minute=2)
    
    assert limiter.check_limit("127.0.0.1") is True # Req 1
    assert limiter.check_limit("127.0.0.1") is True # Req 2
    assert limiter.check_limit("127.0.0.1") is False # Req 3 (Blocked)
    
def test_secrets_manager():
    vault = SecretsManager()
    
    val = vault.get_secret("GEMINI_API_KEY")
    assert val == "AIzaSy_MOCK_GEMINI_KEY_39x22_V"
    
    # Test caching
    assert "GEMINI_API_KEY" in vault._cache

def test_security_dashboard_events():
    dashboard = SecurityDashboard()
    mgr = AuthManager()
    
    mgr.login("admin", "password123") # Success
    mgr.login("admin", "wrong") # Fail
    
    stats = dashboard.get_summary()
    assert stats["logins_success"] >= 1
    assert stats["logins_failed"] >= 1
