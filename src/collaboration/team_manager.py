from typing import List, Optional
from src.agents.discovery import CapabilityDiscovery
from .models import Goal, Team
from .events import acf_events, ACFEvent, ACFEventType

class TeamManager:
    """Forms teams dynamically based on decomposed task requirements."""
    
    def __init__(self, discovery: CapabilityDiscovery):
        self.discovery = discovery
        
    def form_team(self, goal: Goal) -> Optional[Team]:
        required_capabilities = set(task.capability_required for task in goal.tasks)
        team_members = []
        
        for cap in required_capabilities:
            agent = self.discovery.find_agent_for_capability(cap, goal.tenant_id)
            if not agent:
                acf_events.emit(ACFEvent(
                    event_type=ACFEventType.TEAM_FORMATION_FAILED,
                    goal_id=goal.goal_id,
                    tenant_id=goal.tenant_id,
                    payload={"missing_capability": cap}
                ))
                return None
            team_members.append(agent.agent_id)
            
        team = Team(goal_id=goal.goal_id, member_agent_ids=team_members)
        acf_events.emit(ACFEvent(
            event_type=ACFEventType.TEAM_CREATED,
            goal_id=goal.goal_id,
            team_id=team.team_id,
            tenant_id=goal.tenant_id
        ))
        
        return team
