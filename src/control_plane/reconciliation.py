from typing import Optional
from .models import DesiredState, ActualState, ActionRequest
from .orchestrator import AECPOrchestrator
from .events import aecp_events, AECPEvent, AECPEventType

class ReconciliationEngine:
    """Detects configuration drift and generates corrective actions."""
    
    def __init__(self, orchestrator: AECPOrchestrator):
        self.orchestrator = orchestrator
        
    def reconcile(self, desired: DesiredState, actual: ActualState, tenant_id: str):
        # Extremely simplified drift detection
        drift_detected = False
        action_payload = {}
        
        for k, v in desired.config.items():
            if k not in actual.config or actual.config[k] != v:
                drift_detected = True
                action_payload[k] = v
                
        if drift_detected:
            # Generate corrective action
            request = ActionRequest(
                capability_name="Apply Configuration",
                tenant_id=tenant_id,
                payload=action_payload,
                requester="reconciliation_engine"
            )
            
            success = self.orchestrator.process_action(request)
            
            if success:
                aecp_events.emit(AECPEvent(
                    event_type=AECPEventType.STATE_RECONCILED,
                    tenant_id=tenant_id,
                    payload={"fixes_applied": list(action_payload.keys())}
                ))
            else:
                aecp_events.emit(AECPEvent(
                    event_type=AECPEventType.RECONCILIATION_FAILED,
                    tenant_id=tenant_id
                ))
