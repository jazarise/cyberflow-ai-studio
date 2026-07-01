import pytest
from src.collaboration.models import Goal, ConsensusVote, ConsensusProtocol
from src.collaboration.task_decomposer import TaskDecomposer
from src.collaboration.team_manager import TeamManager
from src.collaboration.coordinator import Coordinator
from src.collaboration.consensus import ConsensusEngine
from src.collaboration.shared_context import SharedContextManager

from src.agents.registry import AgentRegistry
from src.agents.models import AgentRegistration, AgentCapability, SandboxConfig, AgentState
from src.agents.discovery import CapabilityDiscovery
from src.agents.scheduler import TaskScheduler
from src.agents.execution import ExecutionEngine
from src.agents.sandbox import ExecutionSandbox
from src.agents.lifecycle import LifecycleManager

@pytest.fixture
def collaboration_setup():
    # Setup MAOS stubs
    registry = AgentRegistry()
    discovery = CapabilityDiscovery(registry)
    lifecycle = LifecycleManager()
    sandbox = ExecutionSandbox()
    execution = ExecutionEngine(sandbox, lifecycle)
    scheduler = TaskScheduler(discovery, execution)
    
    # Register agents to be discovered
    a1 = AgentRegistration(
        agent_id="agent-research", name="Researcher", version="1", tenant_id="t1", owner="u",
        capabilities=[AgentCapability(name="Research", description="")],
        sandbox=SandboxConfig(), state=AgentState.READY
    )
    a2 = AgentRegistration(
        agent_id="agent-render", name="Renderer", version="1", tenant_id="t1", owner="u",
        capabilities=[AgentCapability(name="Render Video", description="")],
        sandbox=SandboxConfig(), state=AgentState.READY
    )
    registry.register(a1)
    registry.register(a2)
    
    # ACF Setup
    decomposer = TaskDecomposer()
    team_manager = TeamManager(discovery)
    coordinator = Coordinator(scheduler)
    consensus = ConsensusEngine()
    shared_context = SharedContextManager()
    
    return decomposer, team_manager, coordinator, consensus, shared_context

def test_full_collaboration_cycle(collaboration_setup):
    decomposer, team_manager, coordinator, _, _ = collaboration_setup
    
    # 1. Goal Submission
    goal = Goal(description="Create a YouTube cybersecurity lesson", tenant_id="t1")
    
    # 2. Decompose Goal
    decomposer.decompose(goal)
    assert len(goal.tasks) == 2
    
    # 3. Form Team
    team = team_manager.form_team(goal)
    assert team is not None
    assert len(team.member_agent_ids) == 2
    
    # 4. Delegate and Execute
    success = coordinator.execute_goal(goal, team)
    assert success is True
    assert goal.tasks[0].status == "COMPLETED"
    assert goal.tasks[0].assigned_agent_id == "agent-research"

def test_consensus_engine(collaboration_setup):
    _, _, _, consensus, _ = collaboration_setup
    
    # Three agents vote
    votes = [
        ConsensusVote(agent_id="a1", proposal_id="draft-A", confidence=0.9),
        ConsensusVote(agent_id="a2", proposal_id="draft-A", confidence=0.8),
        ConsensusVote(agent_id="a3", proposal_id="draft-B", confidence=0.95),
    ]
    
    # Protocol: Majority
    winner = consensus.resolve_votes(votes, ConsensusProtocol.MAJORITY_VOTE)
    assert winner == "draft-A"

def test_shared_context_isolation(collaboration_setup):
    _, _, _, _, shared_context = collaboration_setup
    
    # Tenant 1 creates context
    ctx = shared_context.create_context("ctx-123", "tenant-1")
    shared_context.update_context("ctx-123", "tenant-1", "script_draft", "Hello World")
    
    # Tenant 1 can read
    read_ctx = shared_context.read_context("ctx-123", "tenant-1")
    assert read_ctx is not None
    assert read_ctx.data["script_draft"] == "Hello World"
    assert read_ctx.version == 2
    
    # Tenant 2 cannot read
    blocked_ctx = shared_context.read_context("ctx-123", "tenant-2")
    assert blocked_ctx is None
