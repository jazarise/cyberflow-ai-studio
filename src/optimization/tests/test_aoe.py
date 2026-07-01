import pytest
from src.optimization.engine import OptimizationEngine
from src.optimization.models import ApprovalState, OptimizationPlan

@pytest.fixture
def aoe_setup():
    return OptimizationEngine()

def test_aoe_cycle_auto_approve(aoe_setup):
    engine = aoe_setup
    
    # Inject mock metric that triggers cache tuning (which is AUTO_APPROVE)
    engine.analyzer.get_latest_snapshots = lambda: {"cache.hit_rate": 0.10}
    
    engine.run_cycle()
    
    # 1 Plan should be generated, auto-approved, and executed.
    assert len(engine.history) == 1
    plan, outcome, explanation = engine.history[0]
    
    assert plan.action_type == "TUNE_CACHE_PARAMETERS"
    assert plan.approval_state == ApprovalState.AUTO_APPROVED
    assert outcome.success is True
    assert "Optimization executed successfully" in explanation

def test_aoe_cycle_requires_approval(aoe_setup):
    engine = aoe_setup
    
    # Inject mock metric that triggers AI model routing change (which is REQUIRES_APPROVAL)
    engine.analyzer.get_latest_snapshots = lambda: {"ai_model_hub.cost_per_request": 0.05}
    
    engine.run_cycle()
    
    # The plan should sit in the recommendation queue and NOT be in history yet.
    assert len(engine.history) == 0
    
    pending = engine.queue.get_pending()
    assert len(pending) == 1
    plan = pending[0]
    assert plan.action_type == "UPDATE_ROUTING_POLICY"
    assert plan.approval_state == ApprovalState.PENDING
    
    # Now explicitly approve it
    engine.queue.approve(plan.plan_id)
    engine.process_queue()
    
    assert len(engine.history) == 1
    assert engine.history[0][1].success is True

def test_execution_failure_and_rollback(aoe_setup):
    engine = aoe_setup
    
    plan = OptimizationPlan(
        opportunity_id="test-1",
        action_type="FORCE_FAIL_TEST",
        target_component="test",
        expected_benefit="test",
        rollback_strategy="TEST_ROLLBACK"
    )
    plan.approval_state = ApprovalState.PENDING
    engine.queue.add_to_queue(plan)
    engine.queue.approve(plan.plan_id)
    
    engine.process_queue()
    
    # Plan fails execution, triggering rollback. History should still log the failed outcome.
    assert len(engine.history) == 1
    outcome = engine.history[0][1]
    
    assert outcome.success is False
    assert outcome.actual_impact == "Execution failed."

def test_policy_denial(aoe_setup):
    engine = aoe_setup
    
    plan = OptimizationPlan(
        opportunity_id="test-2",
        action_type="BYPASS_SECURITY",
        target_component="auth",
        expected_benefit="speed up login",
        rollback_strategy="NONE"
    )
    
    is_valid = engine.validator.validate(plan)
    
    assert is_valid is False
    assert plan.approval_state == ApprovalState.REJECTED
