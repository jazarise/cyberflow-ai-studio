from typing import Optional
from .models import ExecutionContext, ExecutionState
from .state_store import StateStore
from .events import laee_events, LAEEEvent, LAEEEventType

class RecoveryManager:
    """Rehydrates execution context from last checkpoint."""
    
    def __init__(self, store: StateStore):
        self.store = store
        
    def recover(self, checkpoint_id: str) -> Optional[ExecutionContext]:
        chk = self.store.load_checkpoint(checkpoint_id)
        if not chk:
            return None
            
        context = chk.context_snapshot
        context.state = ExecutionState.RECOVERING
        
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.RECOVERY_STARTED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id,
            checkpoint_id=checkpoint_id
        ))
        
        # In real scenario, we'd rebuild active connections here
        context.state = ExecutionState.RUNNING
        
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.RECOVERY_COMPLETED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id
        ))
        
        return context
