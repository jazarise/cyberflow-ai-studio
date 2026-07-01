from .models import AgentRegistration, SandboxConfig
from .events import agent_events, AgentEvent, AgentEventType

class ExecutionSandbox:
    """Intercepts and verifies capabilities/tools before execution."""
    
    def check_tool_access(self, agent: AgentRegistration, tool_name: str) -> bool:
        if tool_name not in agent.sandbox.allowed_tools:
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.SANDBOX_VIOLATION,
                agent_id=agent.agent_id,
                payload={"tool_name": tool_name}
            ))
            return False
        return True
