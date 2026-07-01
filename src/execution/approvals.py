from typing import Dict, Optional
from .models import ExecutionContext, ExecutionState, ApprovalRequest, ApprovalStatus
from .checkpoint import CheckpointManager
from .events import laee_events, LAEEEvent, LAEEEventType

class ApprovalsManager:
    """Handles Human-in-the-Loop approval gates."""
    
    def __init__(self, checkpoint_manager: CheckpointManager):
        self.checkpoint_manager = checkpoint_manager
        self.pending_approvals: Dict[str, ApprovalRequest] = {}
        
    def request_approval(self, context: ExecutionContext, task_id: str, reason: str) -> ApprovalRequest:
        # Pause execution and take a checkpoint
        context.state = ExecutionState.PENDING_APPROVAL
        self.checkpoint_manager.take_checkpoint(context)
        
        req = ApprovalRequest(
            execution_id=context.execution_id,
            task_id=task_id,
            reason=reason
        )
        self.pending_approvals[req.approval_id] = req
        
        laee_events.emit(LAEEEvent(
            event_type=LAEEEventType.APPROVAL_REQUESTED,
            execution_id=context.execution_id,
            plan_id=context.plan_id,
            tenant_id=context.tenant_id,
            payload={"approval_id": req.approval_id, "reason": reason}
        ))
        
        return req
        
    def resolve_approval(self, context: ExecutionContext, approval_id: str, grant: bool) -> bool:
        req = self.pending_approvals.get(approval_id)
        if not req:
            return False
            
        if grant:
            req.status = ApprovalStatus.APPROVED
            context.state = ExecutionState.RUNNING
            laee_events.emit(LAEEEvent(
                event_type=LAEEEventType.APPROVAL_GRANTED,
                execution_id=context.execution_id,
                tenant_id=context.tenant_id,
                payload={"approval_id": approval_id}
            ))
            laee_events.emit(LAEEEvent(
                event_type=LAEEEventType.EXECUTION_RESUMED,
                execution_id=context.execution_id,
                tenant_id=context.tenant_id
            ))
        else:
            req.status = ApprovalStatus.REJECTED
            context.state = ExecutionState.FAILED
            
        return True
