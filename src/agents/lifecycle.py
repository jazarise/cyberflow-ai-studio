from .models import AgentRegistration, AgentState
from .events import agent_events, AgentEvent, AgentEventType

class LifecycleManager:
    """Manages agent state transitions."""
    
    def transition(self, agent: AgentRegistration, new_state: AgentState):
        agent.state = new_state
        if new_state == AgentState.READY:
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.AGENT_READY,
                agent_id=agent.agent_id
            ))
        elif new_state == AgentState.FAILED:
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.AGENT_FAILED,
                agent_id=agent.agent_id
            ))
