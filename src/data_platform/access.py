from typing import List
from .models import Dataset, SecurityClassification, AccessLevel
from .events import edp_events, EDPEvent, EDPEventType

class AccessControl:
    """Manages RBAC/ABAC and tenant isolation."""
    
    def __init__(self):
        # mock permissions store
        self.tenant_permissions = {
            "tenant-1": ["ds-public", "ds-internal-t1"],
            "tenant-2": ["ds-public", "ds-internal-t2"]
        }
        
    def check_access(self, dataset: Dataset, tenant_id: str, requested_level: AccessLevel) -> bool:
        # Public data is readable by all
        if dataset.metadata.classification == SecurityClassification.PUBLIC and requested_level == AccessLevel.READ:
            return True
            
        # Tenant isolation
        if dataset.tenant_id != "global" and dataset.tenant_id != tenant_id:
            edp_events.emit(EDPEvent(
                event_type=EDPEventType.ACCESS_DENIED,
                dataset_id=dataset.dataset_id,
                tenant_id=tenant_id,
                payload={"reason": "Tenant isolation violation"}
            ))
            return False
            
        # Security Classification specific
        if dataset.metadata.classification in [SecurityClassification.CONFIDENTIAL, SecurityClassification.RESTRICTED]:
            # mock strict check
            if requested_level != AccessLevel.READ:
                edp_events.emit(EDPEvent(
                    event_type=EDPEventType.ACCESS_DENIED,
                    dataset_id=dataset.dataset_id,
                    tenant_id=tenant_id,
                    payload={"reason": "Write access denied for restricted classification"}
                ))
                return False
                
        return True
