import logging
from typing import Dict, List, Optional
from .models import ApprovalRequest, AutonomousDecision, DecisionStatus, Explanation
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class ApprovalManager:
    def __init__(self):
        self.pending_requests: Dict[str, ApprovalRequest] = {}

    def request_approval(self, decision: AutonomousDecision, explanation: Explanation) -> ApprovalRequest:
        decision.status = DecisionStatus.PENDING_REVIEW
        req = ApprovalRequest(
            decision=decision,
            workflow_id=decision.goal_id,
            reason=f"Approval required for action: {decision.action_type}. Reason: {explanation.reason}"
        )
        self.pending_requests[req.request_id] = req
        
        autonomy_events.emit(AutonomyEvent(
            event_type=AutonomyEventType.APPROVAL_REQUESTED,
            tenant_id=decision.tenant_id,
            decision_id=decision.decision_id,
            payload={"request_id": req.request_id, "reason": req.reason}
        ))
        
        logger.warning(f"Execution paused. Awaiting human approval for {decision.decision_id} (Request ID: {req.request_id})")
        return req

    def resolve_approval(self, request_id: str, approved: bool) -> bool:
        if request_id not in self.pending_requests:
            return False
            
        req = self.pending_requests.pop(request_id)
        req.decision.status = DecisionStatus.APPROVED if approved else DecisionStatus.REJECTED
        
        autonomy_events.emit(AutonomyEvent(
            event_type=AutonomyEventType.APPROVAL_RESOLVED,
            tenant_id=req.decision.tenant_id,
            decision_id=req.decision.decision_id,
            payload={"request_id": request_id, "approved": approved}
        ))
        
        logger.info(f"Approval request {request_id} resolved: {'APPROVED' if approved else 'REJECTED'}")
        return True

    def get_pending(self, tenant_id: Optional[str] = None) -> List[ApprovalRequest]:
        if tenant_id:
            return [req for req in self.pending_requests.values() if req.decision.tenant_id == tenant_id]
        return list(self.pending_requests.values())
