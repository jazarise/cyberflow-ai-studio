from .models import ExecutionContext, Checkpoint
from .state_store import StateStore
from .events import laee_events, LAEEEvent, LAEEEventType

class CheckpointManager:
    """Snapshots execution context."""
    
    def __init__(self, store: StateStore):
        self.store = store
        
    def take_checkpoint(self, context: ExecutionContext) -> Checkpoint:
        chk = Checkpoint(execution_id=context.execution_id, context_snapshot=context)
        self.store.save_checkpoint(chk)
        
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.CHECKPOINT_CREATED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id,
            checkpoint_id=chk.checkpoint_id
        ))
        return chk
