from typing import Optional
from .models import ExecutionContext, ExecutionState
from .events import laee_events, LAEEEvent, LAEEEventType

class LAEEExecutor:
    """Steps through the execution DAG."""
    
    def start_execution(self, context: ExecutionContext) -> bool:
        context.state = ExecutionState.RUNNING
        
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.EXECUTION_STARTED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id
        ))
        
        # We simulate executing the first task
        if context.active_tasks:
            task = context.active_tasks.pop(0)
            context.completed_tasks.append(task)
            
        return True
        
    def complete_execution(self, context: ExecutionContext):
        context.state = ExecutionState.COMPLETED
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.EXECUTION_COMPLETED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id
        ))
