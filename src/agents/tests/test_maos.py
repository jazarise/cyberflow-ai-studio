import pytest
from src.agents.models import (
    AgentRegistration, AgentCapability, SandboxConfig, 
    AgentState, Task, AgentMessage, MessageType
)
from src.agents.registry import AgentRegistry
from src.agents.capabilities import CapabilityManager
from src.agents.discovery import CapabilityDiscovery
from src.agents.lifecycle import LifecycleManager
from src.agents.supervisor import AgentSupervisor
from src.agents.heartbeat import HeartbeatMonitor
from src.agents.sandbox import ExecutionSandbox
from src.agents.execution import ExecutionEngine
from src.agents.scheduler import TaskScheduler
from src.agents.mailbox import Mailbox
from src.agents.messaging import MessagingBus
import time

@pytest.fixture
def maos_setup():
    registry = AgentRegistry()
    discovery = CapabilityDiscovery(registry)
    lifecycle = LifecycleManager()
    sandbox = ExecutionSandbox()
    execution = ExecutionEngine(sandbox, lifecycle)
    scheduler = TaskScheduler(discovery, execution)
    
    monitor = HeartbeatMonitor(registry)
    supervisor = AgentSupervisor(registry, lifecycle)
    
    mailbox = Mailbox()
    messaging = MessagingBus(registry, mailbox)
    
    return registry, discovery, scheduler, sandbox, supervisor, monitor, messaging, mailbox

def test_capability_discovery_and_scheduling(maos_setup):
    registry, discovery, scheduler, _, _, _, _, _ = maos_setup
    
    # 1. Register agents
    agent1 = AgentRegistration(
        agent_id="agent-1",
        name="ResearchAgent",
        version="1.0",
        tenant_id="tenant-1",
        owner="user",
        capabilities=[AgentCapability(name="Research", description="")],
        sandbox=SandboxConfig(allowed_tools=["web_search"])
    )
    # Note: State is CREATED by default, but Discovery filters by READY or RUNNING
    agent1.state = AgentState.READY
    registry.register(agent1)
    
    agent2 = AgentRegistration(
        agent_id="agent-2",
        name="RenderAgent",
        version="1.0",
        tenant_id="tenant-1",
        owner="user",
        capabilities=[AgentCapability(name="Render Video", description="")],
        sandbox=SandboxConfig(allowed_tools=["ffmpeg"])
    )
    agent2.state = AgentState.READY
    registry.register(agent2)
    
    # 2. Submit a Task for Rendering
    task = Task(capability_name="Render Video", payload={"file": "test.mp4"})
    
    # 3. Schedule
    success = scheduler.schedule(task, tenant_id="tenant-1")
    
    # Verify it routed to agent-2 and executed
    assert success is True
    assert task.assigned_agent == "agent-2"
    assert task.status == "COMPLETED"

def test_sandbox_violation(maos_setup):
    registry, discovery, scheduler, sandbox, supervisor, _, _, _ = maos_setup
    
    agent = AgentRegistration(
        agent_id="rogue-agent",
        name="Rogue",
        version="1.0",
        tenant_id="tenant-1",
        owner="hacker",
        capabilities=[AgentCapability(name="Hack", description="")],
        sandbox=SandboxConfig(allowed_tools=["safe_tool"])
    )
    agent.state = AgentState.READY
    registry.register(agent)
    
    # Task attempts to use a tool not in allowed_tools
    task = Task(capability_name="Hack", payload={"tool_required": "database_drop"})
    
    # Execution should fail due to sandbox block
    success = scheduler.schedule(task, tenant_id="tenant-1")
    assert success is False
    # The sandbox intercepts it. The supervisor should transition agent to FAILED
    supervisor.handle_sandbox_violation("rogue-agent")
    assert agent.state == AgentState.FAILED

def test_heartbeat_supervisor(maos_setup):
    registry, _, _, _, supervisor, monitor, _, _ = maos_setup
    
    agent = AgentRegistration(
        agent_id="lazy-agent",
        name="Lazy",
        version="1.0",
        tenant_id="tenant-1",
        owner="user",
        capabilities=[],
        sandbox=SandboxConfig(),
        last_heartbeat=time.time() - 100 # Heartbeat 100s ago
    )
    agent.state = AgentState.RUNNING
    registry.register(agent)
    
    failed_agents = monitor.check_heartbeats(timeout_seconds=60)
    assert "lazy-agent" in failed_agents
    
    for aid in failed_agents:
        supervisor.handle_heartbeat_timeout(aid)
        
    assert agent.state == AgentState.FAILED

def test_inter_agent_messaging(maos_setup):
    registry, _, _, _, _, _, messaging, mailbox = maos_setup
    
    # Receiver agent
    agent = AgentRegistration(
        agent_id="receiver-1",
        name="Receiver",
        version="1.0",
        tenant_id="tenant-1",
        owner="user",
        capabilities=[],
        sandbox=SandboxConfig()
    )
    registry.register(agent)
    
    # Send message
    msg = AgentMessage(
        type=MessageType.REQUEST,
        sender_id="sender-1",
        receiver_id="receiver-1",
        payload={"query": "status"}
    )
    
    success = messaging.send(msg)
    assert success is True
    
    # Check mailbox
    queued_messages = mailbox.read("receiver-1")
    assert len(queued_messages) == 1
    assert queued_messages[0].payload["query"] == "status"
