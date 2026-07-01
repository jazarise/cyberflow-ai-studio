import pytest
import os
from src.collaboration.models import Role, ContentState, User
from src.collaboration.auth import AuthManager
from src.collaboration.permissions import PermissionEngine
from src.collaboration.workflow import WorkflowEngine
from src.collaboration.audit import AuditLogger
from src.collaboration.reviews import ReviewManager

def test_auth_manager():
    auth = AuthManager()
    user = auth.get_user_context("admin_jaish")
    assert user is not None
    assert user.roles.get("RedTeamJourney") == Role.OWNER

def test_permissions():
    auth = AuthManager()
    owner = auth.get_user_context("admin_jaish")
    viewer = auth.get_user_context("viewer_alice")
    
    assert PermissionEngine.can_publish(owner, "RedTeamJourney") is True
    assert PermissionEngine.can_publish(viewer, "RedTeamJourney") is False

def test_workflow_state_machine(tmp_path):
    audit = AuditLogger(base_dir=str(tmp_path))
    wf = WorkflowEngine(audit)
    auth = AuthManager()
    owner = auth.get_user_context("admin_jaish")
    viewer = auth.get_user_context("viewer_alice")
    
    # Valid transition (Draft -> Under Review)
    assert wf.transition(owner, "RedTeamJourney", "job_1", ContentState.DRAFT, ContentState.UNDER_REVIEW) is True
    
    # Invalid transition structurally (Draft -> Published)
    assert wf.transition(owner, "RedTeamJourney", "job_1", ContentState.DRAFT, ContentState.PUBLISHED) is False
    
    # Invalid transition via permissions (Viewer trying to approve)
    assert wf.transition(viewer, "RedTeamJourney", "job_1", ContentState.UNDER_REVIEW, ContentState.APPROVED) is False

def test_audit_log(tmp_path):
    audit = AuditLogger(base_dir=str(tmp_path))
    audit.log("WS1", "U1", "TEST_ACTION", "T1")
    
    log_file = os.path.join(str(tmp_path), "WS1", "audit.jsonl")
    assert os.path.exists(log_file)
    with open(log_file, "r") as f:
        content = f.read()
        assert "TEST_ACTION" in content
        assert "U1" in content

def test_review_manager():
    rm = ReviewManager()
    auth = AuthManager()
    bob = auth.get_user_context("reviewer_bob")
    
    assert rm.meets_policy("job_1", required_approvals=1) is False
    rm.add_approval("job_1", bob)
    assert rm.meets_policy("job_1", required_approvals=1) is True
