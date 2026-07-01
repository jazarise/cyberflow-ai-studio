import pytest
from src.autonomy.manager import AutonomyManager
from src.autonomy.models import WorkflowGoal, ConfidenceLevel, DecisionStatus

def test_autonomy_high_confidence_bypass():
    manager = AutonomyManager()
    goal = WorkflowGoal(goal_id="g1", description="Create a standard lesson")
    
    # "standard lesson" -> high confidence -> bypasses approvals
    result = manager.process_goal(goal)
    
    assert result["status"] == "COMPLETED"
    assert "Research" in result["steps_executed"]
    assert result["decision"]["confidence"] == ConfidenceLevel.HIGH
    assert result["decision"]["status"] == DecisionStatus.AUTOMATED

def test_autonomy_low_confidence_requires_approval():
    manager = AutonomyManager()
    goal = WorkflowGoal(goal_id="g2", description="URGENT Create a custom lesson")
    
    # "URGENT" -> lowers confidence -> requires HITL approval
    result = manager.process_goal(goal)
    
    assert result["status"] == "AWAITING_APPROVAL"
    assert "request_id" in result
    
    req_id = result["request_id"]
    pending = manager.approvals.get_pending()
    assert len(pending) == 1
    assert pending[0].request_id == req_id
    
    # Manually approve
    manager.approvals.resolve_approval(req_id, approved=True)
    assert len(manager.approvals.get_pending()) == 0

def test_autonomy_simulation_mode():
    manager = AutonomyManager()
    goal = WorkflowGoal(goal_id="g3", description="Do something simple")
    
    result = manager.process_goal(goal, simulate_only=True)
    
    assert result["status"] == "SIMULATED"
    assert "simulation" in result
    assert result["simulation"]["workflow_id"] == "g3"
    assert result["simulation"]["estimated_duration_seconds"] == 240.0 # 2 steps * 120
