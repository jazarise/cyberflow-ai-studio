from .registry import AgentRegistry
from .lifecycle import LifecycleManager
from .heartbeat import HeartbeatMonitor
from .models import AgentState
from .events import agent_events, AgentEvent, AgentEventType

class AgentSupervisor:
    """Watches agents and acts on failures (e.g. Heartbeat timeouts)."""
    
    def __init__(self, registry: AgentRegistry, lifecycle: LifecycleManager):
        self.registry = registry
        self.lifecycle = lifecycle
        
    def handle_heartbeat_timeout(self, agent_id: str):
        agent = self.registry.get_agent(agent_id)
        if agent:
            # We fail it. A real system might retry depending on policy.
            self.lifecycle.transition(agent, AgentState.FAILED)
            
    def handle_sandbox_violation(self, agent_id: str):
        agent = self.registry.get_agent(agent_id)
        if agent:
            # Instantly kill and fail
            self.lifecycle.transition(agent, AgentState.FAILED)
