from .models import ActionRequest, PolicyDecision
from .routing import Router
from .policies import PolicyEngine
from .approvals import ApprovalManager
from .execution import ExecutionEngine
from .events import aecp_events, AECPEvent, AECPEventType

class AECPOrchestrator:
    """Apex coordinator for processing control actions."""
    
    def __init__(self, router: Router, policy_engine: PolicyEngine, approvals: ApprovalManager, execution: ExecutionEngine):
        self.router = router
        self.policy_engine = policy_engine
        self.approvals = approvals
        self.execution = execution
        
    def process_action(self, request: ActionRequest) -> bool:
        # 1. Routing
        service = self.router.route(request)
        if not service:
            return False
            
        # 2. Policy
        decision = self.policy_engine.evaluate(request)
        if decision == PolicyDecision.DENY:
            return False
            
        if decision == PolicyDecision.ESCALATE:
            # In a real system, we'd pause and wait async. We mock drop it here unless pre-approved
            # Test harness handles pre-approval simulation if needed.
            return False 
            
        # 3. Execution
        return self.execution.execute(request, service)
