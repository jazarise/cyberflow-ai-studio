import time
from .registry import AgentRegistry
from .lifecycle import LifecycleManager
from .models import AgentState
from .events import agent_events, AgentEvent, AgentEventType

class HeartbeatMonitor:
    """Tracks active agents for dead-agent detection."""
    
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        
    def check_heartbeats(self, timeout_seconds: int = 60) -> list[str]:
        now = time.time()
        failed_agents = []
        for agent in self.registry.list_agents():
            if agent.state in [AgentState.READY, AgentState.RUNNING]:
                if now - agent.last_heartbeat > timeout_seconds:
                    failed_agents.append(agent.agent_id)
                    agent_events.emit(AgentEvent(
                        event_type=AgentEventType.HEARTBEAT_TIMEOUT,
                        agent_id=agent.agent_id
                    ))
        return failed_agents
