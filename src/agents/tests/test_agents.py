import pytest
from src.agents.manager import MultiAgentManager
from src.agents.models import AgentDef
from src.agents.events import agent_events, AgentEvent, AgentEventType

def test_agent_registration_and_discovery():
    manager = MultiAgentManager()
    
    agent1 = AgentDef(agent_id="researcher_1", name="Researcher", capabilities=["research"])
    agent2 = AgentDef(agent_id="scripter_1", name="Scripter", capabilities=["scripting"])
    
    manager.registry.register(agent1)
    manager.registry.register(agent2)
    
    found = manager.registry.find_capable_agent(["scripting"])
    assert found is not None
    assert found.agent_id == "scripter_1"
    
    not_found = manager.registry.find_capable_agent(["rendering"])
    assert not_found is None

def test_shared_memory():
    manager = MultiAgentManager()
    
    manager.memory.write("topic", "DNS Resolution", scope="workflow")
    val = manager.memory.read("topic", scope="workflow")
    
    assert val == "DNS Resolution"
    
    with pytest.raises(ValueError):
        manager.memory.write("topic", "test", scope="invalid_scope")

def test_safety_enforcer():
    manager = MultiAgentManager()
    
    # Check block on destructive tool
    allowed = manager.safety.enforce_tool_execution("agent_1", "delete_database", {})
    assert allowed is False
    
    # Check block on low confidence
    allowed = manager.safety.enforce_confidence("agent_1", "task_1", 0.50)
    assert allowed is False
    
    # Check pass on high confidence
    allowed = manager.safety.enforce_confidence("agent_1", "task_2", 0.99)
    assert allowed is True

def test_end_to_end_goal_execution():
    manager = MultiAgentManager()
    
    # Register agents needed for "Create DNS Lesson"
    manager.registry.register(AgentDef(agent_id="a1", name="Res", capabilities=["research"]))
    manager.registry.register(AgentDef(agent_id="a2", name="Scr", capabilities=["scripting"]))
    
    # Planner should output tasks needing "research" and "scripting"
    success = manager.run_goal("Create DNS Lesson")
    
    assert success is True
