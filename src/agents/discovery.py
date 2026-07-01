from typing import List, Optional
from .registry import AgentRegistry
from .models import AgentRegistration, AgentState

class CapabilityDiscovery:
    """Discovers agents capable of fulfilling a requested task."""
    
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        
    def find_agent_for_capability(self, capability_name: str, tenant_id: str) -> Optional[AgentRegistration]:
        for agent in self.registry.list_agents():
            if agent.state not in [AgentState.READY, AgentState.RUNNING]:
                continue
                
            if agent.tenant_id != tenant_id and agent.tenant_id != "global":
                continue
                
            for cap in agent.capabilities:
                if cap.name == capability_name:
                    return agent
        return None
