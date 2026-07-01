import pytest
from src.learning.models import OptimizationOpportunity, OptimizationTarget, RolloutState
from src.learning.prompt_optimizer import PromptOptimizer
from src.learning.experiments import ExperimentManager
from src.learning.simulator import DigitalTwinSimulator
from src.learning.scoring import ScoringEngine
from src.learning.rollback import RollbackManager
from src.learning.rollout import RolloutManager

@pytest.fixture
def aloe_setup():
    prompt_opt = PromptOptimizer()
    exp_mgr = ExperimentManager()
    simulator = DigitalTwinSimulator()
    scorer = ScoringEngine()
    rollback = RollbackManager()
    rollout = RolloutManager(rollback)
    return prompt_opt, exp_mgr, simulator, scorer, rollback, rollout

def test_optimization_lifecycle(aloe_setup):
    prompt_opt, exp_mgr, simulator, scorer, _, rollout = aloe_setup
    
    # 1. System detects opportunity
    opp = OptimizationOpportunity(
        target=OptimizationTarget.PROMPT,
        description="High token cost on standard summary prompt.",
        tenant_id="tenant-1",
        confidence_score=0.9,
        estimated_impact="Medium",
        risk_level="Low"
    )
    
    # 2. Generate Proposal
    proposal = prompt_opt.generate_proposal(opp)
    assert proposal.proposed_state != proposal.current_state
    
    # 3. Setup Experiment
    exp = exp_mgr.start_experiment(proposal)
    assert exp.state == RolloutState.EXPERIMENTING
    
    # 4. Simulate
    simulator.run_simulation(exp)
    assert exp.state == RolloutState.PENDING
    
    # 5. Score (Mock metrics where candidate is faster)
    exp.control_metrics = {'latency_ms': 500.0}
    exp.candidate_metrics = {'latency_ms': 350.0}
    scorer.evaluate(exp)
    
    assert exp.is_winner is True
    
    # 6. Promote
    rollout.promote(exp)
    assert exp.state == RolloutState.DEPLOYED

def test_rollout_degradation_rollback(aloe_setup):
    prompt_opt, exp_mgr, simulator, scorer, rollback, rollout = aloe_setup
    
    opp = OptimizationOpportunity(
        target=OptimizationTarget.PROMPT,
        description="Test", tenant_id="t1", confidence_score=0.9,
        estimated_impact="Med", risk_level="High"
    )
    
    proposal = prompt_opt.generate_proposal(opp)
    exp = exp_mgr.start_experiment(proposal)
    
    # Force the rollout to fail and trigger rollback
    rollout.promote(exp, force_fail_for_test=True)
    
    assert exp.state == RolloutState.ROLLED_BACK
