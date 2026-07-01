from .models import AgentRegistration, Task, AgentState
from .sandbox import ExecutionSandbox
from .lifecycle import LifecycleManager
from .events import agent_events, AgentEvent, AgentEventType

class ExecutionEngine:
    """Executes the task on the assigned agent."""
    
    def __init__(self, sandbox: ExecutionSandbox, lifecycle: LifecycleManager):
        self.sandbox = sandbox
        self.lifecycle = lifecycle
        
    def execute_task(self, agent: AgentRegistration, task: Task) -> bool:
        # Before starting, check if the task requires a specific tool
        tool_required = task.payload.get("tool_required")
        if tool_required:
            if not self.sandbox.check_tool_access(agent, tool_required):
                # The sandbox intercepts and fires violation event
                return False
                
        self.lifecycle.transition(agent, AgentState.RUNNING)
        task.status = "COMPLETED"
        
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.TASK_COMPLETED,
            agent_id=agent.agent_id,
            task_id=task.task_id
        ))
        
        self.lifecycle.transition(agent, AgentState.READY)
        return True
