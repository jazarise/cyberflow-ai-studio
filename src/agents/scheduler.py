from typing import Optional
from .models import Task
from .discovery import CapabilityDiscovery
from .execution import ExecutionEngine
from .events import agent_events, AgentEvent, AgentEventType

class TaskScheduler:
    """Discovers agents and assigns tasks to them."""
    
    def __init__(self, discovery: CapabilityDiscovery, execution: ExecutionEngine):
        self.discovery = discovery
        self.execution = execution
        
    def schedule(self, task: Task, tenant_id: str) -> bool:
        agent = self.discovery.find_agent_for_capability(task.capability_name, tenant_id)
        if not agent:
            # No agent available
            return False
            
        task.assigned_agent = agent.agent_id
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.TASK_ASSIGNED,
            agent_id=agent.agent_id,
            task_id=task.task_id
        ))
        
        # Execute it
        return self.execution.execute_task(agent, task)
