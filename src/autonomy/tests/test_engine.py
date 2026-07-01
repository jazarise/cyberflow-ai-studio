import pytest
from src.autonomy.engine import AutonomousDecisionEngine
from src.autonomy.models import ExecutionMode, Goal, Priority, PlatformState, DecisionStatus
from src.autonomy.events import autonomy_events, AutonomyEvent, AutonomyEventType

def test_tenant_isolation_in_memory():
    engine = AutonomousDecisionEngine()
    
    goal1 = Goal(tenant_id="tenant-A", description="Reduce queue latency", priority=Priority.HIGH)
    goal2 = Goal(tenant_id="tenant-B", description="Reduce queue latency", priority=Priority.HIGH)
    state = PlatformState()
    
    engine.process_goal(goal1, state)
    engine.process_goal(goal2, state)
    
    tenant_a_history = engine.memory.get_history_for_tenant("tenant-A")
    tenant_b_history = engine.memory.get_history_for_tenant("tenant-B")
    
    assert len(tenant_a_history) > 0
    assert len(tenant_b_history) > 0
    
    for decision in tenant_a_history:
        assert decision.tenant_id == "tenant-A"
        
    for decision in tenant_b_history:
        assert decision.tenant_id == "tenant-B"

def test_policy_denied_actions():
    engine = AutonomousDecisionEngine(execution_mode=ExecutionMode.AUTONOMOUS)
    # This goal triggers "Rotate credentials" which is denied by "Data Management" policy if not careful, 
    # but wait, "Rotate credentials" is in denied_actions for "Data Management".
    goal = Goal(tenant_id="sys", description="Reduce security risk", priority=Priority.HIGH)
    state = PlatformState()
    
    decision = engine.process_goal(goal, state)
    
    # "Rotate credentials" is not denied, but requires approval. Thus it will be routed to PENDING_REVIEW.
    assert decision is not None
    assert decision.action_type == "Rotate credentials"
    assert decision.reasoning.policy.is_allowed == True
    assert decision.reasoning.policy.requires_approval == True
    assert decision.status == DecisionStatus.PENDING_REVIEW

def test_autonomous_execution_allowed():
    engine = AutonomousDecisionEngine(execution_mode=ExecutionMode.AUTONOMOUS)
    goal = Goal(tenant_id="sys", description="Restore failed workflows", priority=Priority.HIGH)
    state = PlatformState()
    
    decision = engine.process_goal(goal, state)
    
    # "Retry failed job" is allowed and has high confidence usually
    assert decision is not None
    assert decision.action_type == "Retry failed job"
    assert decision.status == DecisionStatus.EXECUTED
    assert decision.reasoning.policy.is_allowed == True

def test_rollback_on_failure():
    engine = AutonomousDecisionEngine(execution_mode=ExecutionMode.AUTONOMOUS)
    # High risk action might fail execution (e.g., Rotate credentials has 50% success probability)
    # However, because it's denied by default, we need to approve it manually to test execution.
    goal = Goal(tenant_id="sys", description="Reduce security risk", priority=Priority.HIGH)
    state = PlatformState()
    
    decision = engine.process_goal(goal, state)
    assert decision.status == DecisionStatus.PENDING_REVIEW
    
    # Approve it
    approvals = engine.get_approval_manager().get_pending()
    assert len(approvals) == 1
    req = approvals[0]
    
    # Let's mock the confidence score to ensure it fails
    req.decision.reasoning.final_confidence_score = 40.0 
    
    engine.get_approval_manager().resolve_approval(req.request_id, True)
    
    # Now execute it explicitly as the engine won't auto-execute resolved approvals without a callback
    result = engine.executor.execute(req.decision)
    
    assert result.success == False
    assert result.rollback_executed == True
    assert req.decision.status == DecisionStatus.ROLLED_BACK

def test_explainability_generation():
    engine = AutonomousDecisionEngine(execution_mode=ExecutionMode.SEMI_AUTONOMOUS)
    goal = Goal(tenant_id="sys", description="Reduce queue latency", priority=Priority.MEDIUM)
    state = PlatformState()
    
    decision = engine.process_goal(goal, state)
    
    explanation = engine.explainer.generate_explanation(decision)
    assert explanation is not None
    assert explanation.decision_id == decision.decision_id
    assert "Action" in explanation.reason
    assert "Expected to" in explanation.expected_improvement or "Reduce" in explanation.expected_improvement or "Free up" in explanation.expected_improvement

def test_end_to_end_decision_workflow_events():
    engine = AutonomousDecisionEngine(execution_mode=ExecutionMode.AUTONOMOUS)
    
    events_captured = []
    def event_listener(event: AutonomyEvent):
        events_captured.append(event.event_type)
        
    autonomy_events.subscribe(AutonomyEventType.PLAN_GENERATED, event_listener)
    autonomy_events.subscribe(AutonomyEventType.POLICY_APPROVED, event_listener)
    autonomy_events.subscribe(AutonomyEventType.SIMULATION_COMPLETED, event_listener)
    autonomy_events.subscribe(AutonomyEventType.DECISION_EXECUTED, event_listener)
    autonomy_events.subscribe(AutonomyEventType.OUTCOME_EVALUATED, event_listener)
    
    goal = Goal(tenant_id="tenant-123", description="Restore failed workflows", priority=Priority.HIGH)
    state = PlatformState()
    
    engine.process_goal(goal, state)
    
    assert AutonomyEventType.PLAN_GENERATED in events_captured
    assert AutonomyEventType.POLICY_APPROVED in events_captured
    assert AutonomyEventType.SIMULATION_COMPLETED in events_captured
    assert AutonomyEventType.DECISION_EXECUTED in events_captured
    assert AutonomyEventType.OUTCOME_EVALUATED in events_captured
