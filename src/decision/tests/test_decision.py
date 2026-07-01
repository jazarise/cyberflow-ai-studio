import pytest
from src.decision.decision_engine import DecisionEngine

@pytest.fixture
def engine():
    return DecisionEngine()

def test_decision_lifecycle_cheap_preference(engine):
    # Goal: We have a tiny budget ($1.0). 
    # Option A (Cost: 5.0) should be blocked by Governance.
    # Option B (Cost: 2.0) should be blocked by Governance.
    # Option C (Cost: 0.1, Latency: 4500) should win despite being slow.
    
    outcome = engine.make_decision(
        goal="Publish Networking Course",
        tenant_id="tenant-1",
        budget=1.0
    )
    
    assert outcome.selected_alternative is not None
    assert outcome.selected_alternative.name == "Slow/Cheap"
    assert outcome.is_approved is True
    assert outcome.confidence_score == 1.0 # Only one option remained

def test_decision_lifecycle_latency_preference(engine):
    # Goal: We have a large budget, but strict latency requirements.
    # The default ContextCollector sets preferences to cost_weight=0.6, latency_weight=0.4
    # We will override preferences in the engine manually for the test to force latency win.
    
    # We mock the context collection to prefer latency heavily
    original_collect = engine.context_collector.collect
    
    def mock_collect(goal, tenant_id, budget):
        ctx = original_collect(goal, tenant_id, budget)
        ctx.preferences = {"cost_weight": 0.01, "latency_weight": 0.99}
        return ctx
        
    engine.context_collector.collect = mock_collect
    
    outcome = engine.make_decision(
        goal="Real-time Streaming",
        tenant_id="tenant-1",
        budget=10.0
    )
    
    assert outcome.selected_alternative is not None
    assert outcome.selected_alternative.name == "Fast/Expensive" # Wins due to high latency weight
    assert len(outcome.alternatives) == 3 # All 3 passed governance (budget 10.0 > 5.0)
    assert outcome.explanation.selected_alternative_id == outcome.selected_alternative.alternative_id
