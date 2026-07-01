from typing import Dict, List, Optional
from .models import AgentRegistration
from .events import agent_events, AgentEvent, AgentEventType

class AgentRegistry:
    """Tracks all alive agents."""
    
    def __init__(self):
        self.agents: Dict[str, AgentRegistration] = {}
        
    def register(self, agent: AgentRegistration):
        self.agents[agent.agent_id] = agent
        
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.AGENT_REGISTERED,
            agent_id=agent.agent_id
        ))
        
    def get_agent(self, agent_id: str) -> Optional[AgentRegistration]:
        return self.agents.get(agent_id)
        
    def list_agents(self) -> List[AgentRegistration]:
        return list(self.agents.values())
