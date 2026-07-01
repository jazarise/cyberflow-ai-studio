import logging
from typing import List
from .models import AgentTask, TaskStatus
from .registry import AgentRegistry
from .events import agent_events, AgentEvent, AgentEventType

logger = logging.getLogger(__name__)

class AgentCoordinator:
    """Orchestrates task assignment based on required capabilities."""
    
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        
    def execute_plan(self, tasks: List[AgentTask]) -> bool:
        """Attempts to assign and execute a sequence of tasks."""
        logger.info(f"Coordinator received plan with {len(tasks)} tasks.")
        
        for task in tasks:
            success = self._assign_and_execute(task)
            if not success:
                logger.error(f"Execution failed at task {task.task_id}. Aborting plan.")
                return False
                
        logger.info("All tasks completed successfully.")
        return True

    def _assign_and_execute(self, task: AgentTask) -> bool:
        # 1. Find capable agent
        agent = self.registry.find_capable_agent(task.required_capabilities)
        if not agent:
            logger.error(f"No agent found for capabilities: {task.required_capabilities}")
            task.status = TaskStatus.FAILED
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.TASK_FAILED,
                task_id=task.task_id,
                payload={"reason": "NO_CAPABLE_AGENT"}
            ))
            return False
            
        # 2. Assign
        task.assigned_agent = agent.agent_id
        task.status = TaskStatus.ASSIGNED
        logger.info(f"Assigned task {task.task_id} to agent {agent.name}")
        
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.TASK_ASSIGNED,
            agent_id=agent.agent_id,
            task_id=task.task_id
        ))
        
        # 3. Execute (Mocked execution logic)
        task.status = TaskStatus.EXECUTING
        # ... logic where the agent actually runs ...
        
        # Mock success
        task.status = TaskStatus.COMPLETED
        task.output = {"result": f"Completed {task.goal}"}
        task.confidence = 0.95
        
        logger.info(f"Agent {agent.name} completed task {task.task_id} with confidence {task.confidence}")
        
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.TASK_COMPLETED,
            agent_id=agent.agent_id,
            task_id=task.task_id,
            payload={"output": task.output, "confidence": task.confidence}
        ))
        
        return True
