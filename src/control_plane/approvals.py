from .models import ActionRequest, PolicyDecision

class ApprovalManager:
    """Handles ESCALATE policy decisions requiring manual human review."""
    
    def __init__(self):
        self.pending_approvals = {}
        
    def request_approval(self, request: ActionRequest):
        self.pending_approvals[request.action_id] = request
        
    def approve(self, action_id: str) -> bool:
        if action_id in self.pending_approvals:
            del self.pending_approvals[action_id]
            return True
        return False
